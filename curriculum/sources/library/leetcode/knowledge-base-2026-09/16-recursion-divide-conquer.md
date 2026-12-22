# 16 — Recursion & Divide-and-Conquer

> Recursion is not a trick for tree problems. It is the notation you use when a problem's
> answer is defined in terms of the same problem on smaller input. Get the *contract* right
> and the code writes itself; get it wrong and no amount of debugging helps, because the bug
> is in what the function claims to do, not in how it does it.
>
> Divide-and-conquer is recursion with one extra commitment: the subproblems **partition** the
> input, so nothing is solved twice. The moment that stops being true you are in DP territory
> and must memoise. Knowing exactly where that line sits is the point of this file.

---

## Recognition card

**Structure in one line:** a function that solves an instance by calling itself on strictly
smaller instances and assembling their answers; *divide-and-conquer* is the special case where
the smaller instances are a **partition** of the input (disjoint, covering) and the assembly
step is called **combine**.

**The invariant:** *every recursive call returns exactly what its docstring promises for its
own subinput — no more, no less.* Everything else follows. If `f(x)` is correct for all inputs
smaller than `x`, then `f(x)` must be correct for `x` too; the base case starts the induction.

**Signals in the problem statement:**
- "the array is sorted" plus "count pairs / find the k-th" → sort-and-count or partition-and-discard
- "in O(n log n)" with no obvious sort → a D&C with an O(n) combine
- "all possible ways to …" over an expression / a sequence with a split point → split at every operator
- "merge k …", "the median of two …", "the closest pair" → split, solve, combine
- "x^n with n up to 2³¹", "n up to 10¹⁸" → halve the exponent
- a **tree** in the input at all → recursion is the default, not a choice
- "return the answer for every subtree / every node" → return one thing, record another

**Anti-signals — looks like D&C, is not:**
- *"Ways to reach (m,n) moving right/down."* Subcalls **overlap** — `paths(i-1,j)` and
  `paths(i,j-1)` both call `paths(i-1,j-1)`. A DAG, not a tree → memoise → **23**, **24**.
- *"Longest increasing subsequence."* Subsequences are not contiguous, so left/right/crossing
  does not partition the candidates → **24**.
- *"Maximum subarray"* **is** D&C-able (Pattern 4) — and Kadane does it in one pass. Legal ≠ right.
- *"Find an element in a sorted array"* — binary search is D&C with `a = 1`: one branch
  survives, nothing to combine. Its own topic → **08**.

**Cost table — read the recurrence, get the answer:**

| Shape | Recurrence | Result | Reason |
|---|---|---|---|
| Linear, O(1) work | `T(n)=T(n−1)+O(1)` | O(n) time, **O(n) stack** | n frames, O(1) each |
| Linear, O(n) work | `T(n)=T(n−1)+O(n)` | O(n²) | `n+(n−1)+…+1` |
| Halving, O(1) work | `T(n)=T(n/2)+O(1)` | O(log n) | log₂n levels, one node each |
| Halving, O(n) work | `T(n)=T(n/2)+O(n)` | **O(n)** | `n+n/2+n/4+… < 2n`, root dominates |
| 2-way split, O(1) combine | `T(n)=2T(n/2)+O(1)` | O(n) | n leaves dominate |
| 2-way split, O(n) combine | `T(n)=2T(n/2)+O(n)` | O(n log n) | every level costs exactly n |
| 2-way split, O(n²) combine | `T(n)=2T(n/2)+O(n²)` | O(n²) | root dominates |
| 3-way split, O(1) combine | `T(n)=3T(n/2)+O(1)` | O(n^1.585) | `n^log₂3` leaves |
| Branch 2, depth n | `T(n)=2T(n−1)+O(1)` | O(2ⁿ) | 2ⁿ⁺¹−1 nodes |
| Branch 2, sizes n−1, n−2 | `T(n)=T(n−1)+T(n−2)+O(1)` | O(φⁿ) ≈ O(1.618ⁿ) | Fibonacci tree |

**Template skeleton — the shape only (every line justified in Part 1.2):**

```python
def solve(lo, hi):                      # CONTRACT: the answer for a[lo..hi]
    if hi - lo + 1 <= BASE:             # smallest case the combine step cannot reach
        return base_answer(lo, hi)
    mid = (lo + hi) // 2                # both halves strictly smaller => termination
    left  = solve(lo, mid)              # leap of faith: correct for lo..mid
    right = solve(mid + 1, hi)          # leap of faith: correct for mid+1..hi
    cross = combine(lo, mid, hi)        # the part NEITHER child could see
    return best_of(left, right, cross)  # exhaustive: every answer is left, right, or cross
```

---

## Trick index

The inventory of *moves*. Scan this when stuck; each line is meant to fire on its cue.

1. **Write the contract as one sentence, with units, before typing `def`** — reach for it on
   every recursion; "the number of *edges* on the longest downward path" is a contract, "the
   depth" is not, and if you cannot finish the sentence you have a hope, not an algorithm.
2. **Take the leap of faith** — assume the recursive call meets its contract and refuse to
   trace into it — reach for it the moment you catch yourself simulating two levels deep;
   you are writing an induction step, not a simulation.
3. **Check that the argument strictly shrinks *at the boundary*, and never overlap the
   halves** — reach for it when a recursion raises `RecursionError` instead of returning a
   wrong answer: `go(mid, hi)` with `lo == mid`, or `myPow(x, n − n//2)` at `n = 1`.
4. **Pick the recursion shape from where the answer lives**: value up when a node's answer is
   a pure function of its children's; accumulator *down* when it depends on the path taken to
   get here (a running sum, a `(low, high)` window for BST validation, a remaining budget);
   `nonlocal` when the answer can be realised at any node — reach for it before you add a
   third parameter to "make it work".
5. **Copy the accumulator when you record it (`res.append(path[:])`) and pop after the call**
   — reach for it whenever mutable state travels down; without the copy you store three
   references to one list that is empty by the time you look, and it is a Python bug, not a
   recursion bug.
6. **Read complexity as cost-per-node × number-of-nodes, summed level by level** — reach for
   it instead of pattern-matching a recurrence; the branching factor and the depth are the
   only two numbers you need, and *summing* the levels is what stops you saying "log n levels,
   so n log n" about `T(n) = T(n/2) + O(n)`, whose costs `n, n/2, n/4, …` total **< 2n**:
   Θ(n), root-dominated. That is the most common complexity error in the topic.
7. **Turn a tail recursion straight into a loop** — reach for it whenever nothing happens
   after the recursive call; Python has no TCO, so tail form buys exactly zero stack at
   runtime and the loop is strictly better.
8. **Simulate the stack explicitly: one record per frame holding args, a `pc` naming which
   call site to resume after, a slot per child result, and one shared `ret`** — reach for it
   on "now do it without recursion" when the recursion is *not* tail-shaped.
9. **Say "this recursion is O(n) deep, so on these constraints I'd convert it"** — reach for
   it when the depth is the input size (skewed tree, linked list, 200×200 grid DFS) rather
   than log n; CPython dies at `f(998)`. If you must keep the recursion, run it in a thread
   with `threading.stack_size(...)`, because `sys.setrecursionlimit` alone lets the C stack
   segfault.
10. **Ask "what can be true of the whole that is not true of either half?"** — reach for it at
    the start of every D&C design; the answer *names the combine step*, and the combine step
    is the entire algorithm. Split is always `mid`, solve is always a leap of faith.
11. **Compute `c = log_b a` and compare `f(n)` against `n^c`** — reach for it on
    `T(n) = a·T(n/b) + f(n)`: `f` smaller → leaves dominate `Θ(n^c)`; equal → every level
    costs the same, `Θ(n^c log n)`; larger → root dominates, `Θ(f(n))`.
12. **Drop the master theorem and draw the tree** — reach for it on *subtractive* recurrences
    (`T(n−1)+O(n)` → Θ(n²), `2T(n−1)` → Θ(2ⁿ), `T(n−1)+T(n−2)` → Θ(φⁿ)) and on unbalanced
    splits like quickselect; the theorem describes neither.
13. **Ask whether two different call paths can reach the same subproblem** — reach for it
    *before* writing any memo. Tree → plain D&C and there is nothing to cache (merge sort
    executes 2n−1 bodies for 2n−1 subproblems); DAG → memoise, and switch the complexity
    story to states × work per state (`fib(24)`: 150,049 bodies for 25 subproblems). The
    corollary is a move too: **refuse to memoise a genuine D&C**, where the subproblems are
    disjoint intervals — the cache never hits and you have bought a dict lookup per call.
14. **Read the split's *kind* off the statement** — reach for it to decide D&C versus DP:
    positional splits ("the left half") stay a tree, decisional splits ("take this element or
    not", "cut here or there") accumulate into states that different sequences reach, so they
    are a DAG.
15. **Sort each half freely once you know the pair straddles the split** — reach for it on
    "count pairs `i < j` with …": which side an element sits on already forces `i < j`, so
    positions *inside* a half stop mattering and the quadratic double loop becomes a merge.
16. **Count the cross pairs with a pointer that never resets** — reach for it when the
    predicate is monotone in one argument, so the qualifying set is a *prefix* of the sorted
    right half; ascending `L` makes the prefix length non-decreasing, giving O(|L|+|R|).
17. **Return `(sorted_half, count)` — a two-part contract** — reach for it when the recursion
    needs the sorted array to count cheaply but the caller only wants the number; returning
    the count alone forces a re-sort.
18. **Fuse the count into the merge *only* when the predicate is exactly the merge
    comparison** — reach for `cnt += len(L) - i` on plain inversions; for any other threshold
    (`x > 2y`) count in a **separate pass before** merging, because the merge branches on
    `L[i] > R[j]` and loses which side an element came from. While you are in the merge, take
    `<=` and not `<` on ties: that one character is the whole difference between a stable and
    an unstable merge sort, and stability is what makes it usable for multi-key sorting.
19. **Multiply, never divide** — reach for it whenever a predicate carries a factor: `x > 2*y`
    tested as `x//2 > y` reports 0 pairs for `[3,1]` where the answer is 1.
20. **Carry the original indices through the sort** — reach for it when the answer is wanted
    *per index* rather than as one total (LC 315), so counts accumulate into array slots.
21. **Partition once and read off a final index** — reach for it on "k-th largest / median /
    top k" when you may reorder the input: the pivot lands exactly where it would sit in the
    sorted array, so one whole side is provably not the answer and gets discarded unordered.
22. **Set `target = n − k` for the k-th largest** — reach for it to kill the off-by-one at the
    source; `target = k − 1` answers the k-th *smallest*, and `lo = p + 1` (not `p`) is what
    keeps the range shrinking.
23. **Randomise the pivot** — reach for it always. A fixed last-element pivot on
    already-sorted input costs 12,497,500 comparisons where a random one costs 9,813 — and it
    is a TLE, not a wrong answer, which makes it harder to spot.
24. **Switch to a 3-way (Dutch-flag) partition** — reach for it when the value range is small
    next to `n`, so duplicates are dense; two-way Lomuto on `[7]*20000` is Θ(n²)
    (199,990,000 comparisons) while 3-way finishes in one pass.
25. **Write quickselect as a loop over a *copy* of the input** — reach for it because the
    single recursive call is already in tail position (O(1) stack for free), and because a
    reviewer, and every follow-up question, cares that you did not reorder the caller's list.
26. **Say "expected O(n), worst case O(n²)"** — reach for it whenever quoting quickselect;
    name median-of-medians as the worst-case-linear answer with a constant so large nobody
    ships it.
27. **Demand an O(1) discard proof at an arbitrary `mid`** — reach for it instead of asking
    "is it sorted?"; binary search needs a *decidable discard rule*, and sortedness is only
    the commonest way to get one. The converse is the same move run backwards: when equal
    values can sit at `mid` and `hi` (LC 154, `[1,1,1,0,1]`) the comparison yields no
    information, so **say "duplicates break the discard proof"** and accept that the `hi -= 1`
    repair degrades to O(n).
28. **Anchor the rotated-array comparison on `nums[hi]`, never `nums[lo]`** — reach for it on
    LC 153: on an already-sorted range `nums[mid] > nums[lo]` is true and discards the half
    holding the minimum (`[2,3,4,5,1]` → 5 instead of 1). The right end has no such
    degenerate case.
29. **Pair the loop condition with the update**: `while lo < hi` with `hi = mid`, `while
    lo <= hi` with `hi = mid − 1`; floor `mid` with `hi = mid`, ceiling `mid` with `lo = mid`
    — reach for it every time you write a binary search; mixing them gives an infinite loop,
    not a wrong answer.
30. **Walk the staircase from the top-right corner** — reach for it on a row- and
    column-sorted matrix; the elegant quadrant D&C is `T(n) = 3T(n/2) + O(1) = Θ(n^1.585)`,
    genuinely worse than the O(m+n) walk. Legal, elegant, and the wrong choice.
31. **Split at the midpoint and treat "crossing" as its own restricted problem** — reach for
    it when candidates are *contiguous* ranges and you can say "the only hard case is the one
    that crosses the middle"; left / right / crossing is then exhaustive.
32. **Maximise a suffix of the left and a prefix of the right independently** — reach for it
    when fixing the split point makes the two sides *separable*; that independence is what
    collapses the combine from a quadratic search to two linear scans. If the objective
    couples the sides (a length cap, "max minus min ≤ k"), the pattern stops being cheap.
33. **Scan outward from `mid`, not forward from `lo`** — reach for it in every crossing case:
    the left part must *end at* `mid`. Prefix sums of the left half need not include it, and
    on `[3,−2,5,−1]` that reports 8 instead of 6 by gluing non-contiguous pieces.
34. **Seed a crossing extremum at `−inf`, never 0** — reach for it whenever the candidate must
    be non-empty; 0 admits the empty part and answers **0** on `[−3,−1,−2]` where the answer
    is **−1**. The same seeding bug lives in Kadane (`best = cur = nums[0]`) and in LC 124.
35. **Freeze the combine into a node of (total, best-prefix, best-suffix, best)** — reach for
    it when a max-subarray question becomes a *range query with updates*; that is the one real
    reason to prefer the O(n log n) D&C over O(n) Kadane, which cannot answer ranges at all.
36. **Choose which operator is applied *last*, at every position, and take the Cartesian
    product of the two sides' result lists** — reach for it on "all possible results", "all
    ways to parenthesise", "all valid BSTs": fixing the root is what makes the sides
    independent. Append, never `add` — **do not deduplicate when the problem compares
    multisets**: `"2*3-4*5"` owes you `−10` twice, and a `set` returns 4 values instead of 5.
37. **Use `s.isdigit()` as the base case, not `len(s) == 1`** — reach for it whenever operands
    can be multi-digit; `"11"` otherwise finds no operator, returns `[]`, and empties every
    Cartesian product above it.
38. **Read a small constraint as permission** — reach for it when `len ≤ 20` caps the answer
    at Catalan(9) = 4,862 ≤ 10⁴: the constraint is telling you the intended solution *is*
    exponential, and that enumerating is not a failure of imagination.
39. **Memoise on the substring when the substring is the complete state** — reach for it in
    the split-at-every-operator family, but expect only the recomputation to vanish: 41,990
    bodies become 54 while the output stays 4,862 values. **Memoisation beats an exponential
    process, never an exponential output.**
40. **Pair the inputs off tournament-style instead of folding them into an accumulator** —
    reach for it when the cost of one combine grows with its arguments' size: folding
    re-scans the accumulator k times (O(k·N), 104,000 node visits), pairing touches each
    element once per round (O(N log k), 19,200). Check associativity first — you are
    re-bracketing, and an order-dependent operation forbids it. Split the **index range of
    the lists**, not the data: the halves hold disjoint lists, so one level moves exactly N.
41. **Add a unique tie-breaker to heap tuples: `(val, i, node)`** — reach for it whenever the
    payload has no `__lt__`; a tie on `val` otherwise makes `heapq` compare the nodes and
    raise `TypeError` mid-merge.
42. **Guard the empty input before recursing on index bounds** — reach for it when `k` can be
    0: `go(0, -1)` has `lo != hi` and `mid = -1` (Python floors toward −∞), so it recurses on
    itself forever and you get `RecursionError`, not an index error.
43. **Halve the exponent and reuse `half` once** — reach for it on `n` up to 2³¹ or 10¹⁸.
    Calling `myPow(x, n//2)` *twice* is `T(n) = 2T(n/2) + O(1) = Θ(n)`: 4,194,303 bodies at
    `n = 2²⁰` versus 21. Halving the argument is worthless if you double the calls.
44. **Make the base case the identity element** — reach for it on any halving product: `1.0`
    for multiplication, `0` for addition, the identity matrix for matrix power. A wrong base
    is *squared* on the way back up, so the error compounds (`return x` gives 8.0 at `n = 1`
    and 67,108,864 at `n = 10`).
45. **Normalise the sign exactly once, at entry** — reach for it on negative exponents;
    `(-3)//2 == -2` in Python, so a sign left inside the recursion makes the exponent grow in
    magnitude and diverge.
46. **Swap `*` for any associative operator** — reach for it on "the state after n steps":
    2×2 matrix multiply gives Fibonacci in O(log n), modular multiply gives `pow(a,b,m)`.
    Commutativity is *not* required; a step that depends on *which* step it is kills the trick.
47. **Ask "what is the smallest thing my parent needs from me?" and write RETURNS and RECORDS
    as two separate sentences** — reach for it on every tree problem, and especially when the
    answer can be realised at any node and involves a bend the parent cannot extend
    (diameter, max path sum). What you return is usually *not* the answer to the problem —
    and once you have picked a node/edge convention, **check it on the one-node tree**, where
    mixing "0 for `None`" with "record `L+R+1`" gives 4 instead of 3, and 1 instead of 0.
48. **Clamp a child's contribution with `max(gain, 0)`** — reach for it when values may be
    negative and an empty extension is legal; without it the root is forced to absorb both
    negative children and `[2,-1,-2]` answers −1 instead of 2.
49. **Return a bundle or a sentinel from a tree recursion** — reach for it when the parent
    needs several facts at once (`(height, balanced)`, `(min, max, valid)`) or an early exit
    (`-1` for "already unbalanced").
50. **Add parent pointers or make two passes** — reach for it when information must flow up
    *and then back down* (LC 863's distance-k set goes through the parent); pure bottom-up
    recursion cannot express it.
51. **Classify candidates by their apex — the node on the path closest to the root** — reach
    for it when you must prove a tree recursion misses nothing: every path has exactly one
    apex, you evaluate the best bend at every node, so the max over nodes is the max over
    paths.
52. **Weaken the contract to "the answer if one exists, otherwise any element of the range",
    and let the parent verify** — reach for it when a half need not contain a valid answer at
    all; `[2,2,1,1]` has no majority, so a contract promising one is unsatisfiable.
53. **Count both candidates over the whole *inclusive* range** — reach for it when a
    pigeonhole argument guarantees the answer is *among* the two candidates but says nothing
    about which: "trust the bigger half" fails on `[2,1,1]`, and `range(lo, hi)` instead of
    `range(lo, hi + 1)` silently flips the winner on `[2,2,1,1,2]`.
54. **Reset the Boyer-Moore candidate before updating the count** — reach for it when writing
    the O(n)/O(1) majority pass; the other order immediately decrements the candidate you
    just chose.
55. **Add a verification pass the moment the existence guarantee is dropped** — reach for it
    when "a majority is guaranteed to exist" is *absent* from the statement; neither
    Boyer-Moore nor the D&C detects absence, and both cheerfully return 3 on `[1,2,3]`.

---

# Part 0 — The recursion contract

Everything in this file is an application of this part. Read it once properly.

## 0.1 What a recursive function promises

A recursive function is a **contract**, written in one sentence, of the form:

> "Given `x`, I return `<exactly this>`."

The contract is not a comment. It is the specification you are allowed to assume when you
write the recursive call, and the obligation you must discharge when you write the return
statement. Almost every recursion bug is one of two things:

1. The contract is **vague** ("returns info about the subtree") → the caller does not know
   what it got, so the combine step is guesswork.
2. The contract is **violated by the base case** → the induction never starts.

```python
def count_leaves(node):
    # contract: return the number of leaves in the subtree rooted at node
    if node is None:
        return 0
    if node.left is None and node.right is None:
        return 1
    return count_leaves(node.left) + count_leaves(node.right)
```

Read that last line as: *"I trust that `count_leaves(node.left)` returns the leaf count of the
left subtree — not because I traced it, but because that is what the contract says."*

## 0.2 The three questions

Before writing a line of a recursion, answer these in words:

1. **What does this call return?** — one sentence, precise about units. "The number of
   *edges* on the longest downward path" is a contract; "the depth" is not (nodes or edges?).
2. **What does it need from its children?** — usually *not* the same thing it returns. This
   is the single most productive question in tree problems (Pattern 8).
3. **What is the smallest case, and what is the answer there?** — the base case is the only
   place you are allowed to know an answer without recursing.

If you cannot answer (1) in one sentence, you do not yet have an algorithm; you have a hope.

## 0.3 The leap of faith

When writing the recursive call, do **not** mentally trace into it. Assume it works. This is
not optimism, it is strong induction:

- Base case: the contract holds for the smallest inputs (you check this directly).
- Inductive step: *if* the contract holds for all inputs smaller than `x`, the code you wrote
  makes it hold for `x`.
- Every recursive call is on a strictly smaller input, and size is a non-negative integer →
  the recursion terminates and the contract holds everywhere.

The third bullet is a real proof obligation, not a formality. `myPow_hangs` in Pattern 7
recurses on `n - n//2`, which for `n = 1` is `1` again — it never shrinks, and the call
`myPow_hangs(2.0, 3)` raises `RecursionError` instead of returning `8.0`.

## 0.4 State down vs value up — the three shapes

There are exactly three ways to get an answer out of a recursion, and picking the wrong one
is why some solutions turn into a mess of extra parameters.

```python
def depth_return(node):                    # value flows UP
    if node is None:
        return 0
    return 1 + max(depth_return(node.left), depth_return(node.right))

def depth_accum(node, d, out):             # state flows DOWN, answers land in a sink
    if node is None:
        out.append(d)
        return
    depth_accum(node.left, d + 1, out)
    depth_accum(node.right, d + 1, out)

def depth_global(root):                    # state flows DOWN, answer lives in a closure
    best = 0
    def walk(node, d):
        nonlocal best
        if node is None:
            best = max(best, d)
            return
        walk(node.left, d + 1)
        walk(node.right, d + 1)
    walk(root, 0)
    return best
```

All three compute 3 on `[1,2,3,4,5,null,6]`. When to use which:

| Shape | Natural when | Cost |
|---|---|---|
| **Return-value** | the answer for a node is a pure function of the children's answers | cleanest; composes; easy to prove |
| **Accumulator down** | the answer depends on the *path taken to get here* (running sum, current path, depth, remaining budget) | needs an explicit undo if the state is mutable |
| **Global / `nonlocal`** | you must record something at every node that the parent does not need — the answer is a max/count over all nodes, not a function of the root | fine, but you now have two things to keep straight (Pattern 8) |

**Mixing shapes deliberately is the tree idiom.** `diameterOfBinaryTree` returns *depth* up
(what parents need) and records *diameter* in a closure (the actual answer). Trying to return
the answer is the classic bug — see Pattern 8, mistake 1.

**The mutable-state trap.** When state goes down as a *mutable* object, every `do` needs an
`undo`:

```python
def root_to_leaf(root):
    res = []
    def walk(node, path):
        if node is None:
            return
        path.append(node.val)                       # do
        if node.left is None and node.right is None:
            res.append(path[:])                     # copy: path keeps mutating
        else:
            walk(node.left, path)
            walk(node.right, path)
        path.pop()                                  # undo: restore the caller's state
    walk(root, [])
    return res
```

Replace `path[:]` with `path` and the output on `[1,2,3,4,5,null,6]` becomes
**`[[], [], []]`** instead of `[[1,2,4],[1,2,5],[1,3,6]]` — three references to one list that
is empty by the time you look at it. (Verified.) This is the single most common Python
recursion bug and it is a *Python* bug, not a recursion bug.

## 0.5 Reading complexity off the recursion tree

Draw the tree of calls. Then: **cost per node × number of nodes, summed level by level.**

Two numbers determine everything: the **branching factor** (how many recursive calls per
invocation) and the **depth** (how many levels before the base case).

| | Branching | Depth | Leaves | Total nodes | Work/node | Total |
|---|---|---|---|---|---|---|
| `depth(tree)` | 2 | h | ≤ n | n | O(1) | O(n) |
| Naive `fib(n)` | 2 | n | ~φⁿ | 2·F(n+1)−1 | O(1) | O(φⁿ) |
| `subsets(nums)` | 2 | n | 2ⁿ | 2ⁿ⁺¹−1 | O(n) to copy a leaf | O(2ⁿ·n) |
| `merge_sort` | 2 | log₂n | n | 2n−1 | O(size) | O(n log n) |
| Permutations | n−i | n | n! | — | O(n) to copy | O(n!·n) |

Measured, not asserted: naive `fib` executes exactly `2·F(n+1) − 1` bodies (verified for
n = 0..25). That is **21,891** calls for `fib(20)`, **2,692,537** for `fib(30)` and
**331,160,281** for `fib(40)`. Memoised, `fib(30)` runs **31** bodies.

The merge-sort tree is the one worth internalising, because the "every level costs the same"
picture is what O(n log n) *is*:

```
level 0:            [ n ]                       merge cost n
level 1:      [n/2]      [n/2]                  merge cost n/2 + n/2 = n
level 2:   [n/4][n/4]  [n/4][n/4]               merge cost 4 × n/4  = n
...
level log n: n singletons                       no merge
                                                ------------------------
                                                total  n × log₂n
```

Measured on n = 1024: per-level merge work is `{0:1024, 1:1024, …, 9:1024}`, total 10,240 =
`n·log₂n` exactly.

**When the tree is not uniform**, sum the levels anyway — the geometric series does the work.
For `T(n) = T(n/2) + O(n)` (quickselect's idealised case) the level costs are
`n, n/2, n/4, …`, which sum to **< 2n**: the root dominates and the whole thing is Θ(n), not
Θ(n log n). Getting this one wrong ("there are log n levels so it must be n log n") is the
most common complexity error in this topic.

## 0.6 Head vs tail recursion, and why Python has no TCO

```python
def sum_head(a, i=0):
    if i == len(a):
        return 0
    return a[i] + sum_head(a, i + 1)       # work remains after the call returns

def sum_tail(a, i=0, acc=0):
    if i == len(a):
        return acc
    return sum_tail(a, i + 1, acc + a[i])  # nothing remains after the call

def sum_loop(a):
    i, acc = 0, 0
    while i != len(a):
        i, acc = i + 1, acc + a[i]
    return acc
```

- **Head (body) recursion**: the caller's frame is still needed after the callee returns
  (here, to do the `a[i] + …`). The stack must hold all n frames.
- **Tail recursion**: the caller's frame is dead the instant the call is made. A compiler may
  *reuse* it, turning the recursion into a jump — that is tail-call optimisation.

**Python does not do TCO, deliberately.** Guido's stated reasons: it destroys tracebacks (the
frames you would want in the stack trace are exactly the ones TCO discards), and it makes a
performance-critical property depend on a syntactic detail that is easy to break silently.
Consequence: **in Python, `sum_tail` costs exactly as much stack as `sum_head`.** Writing a
recursion in tail form buys you nothing at runtime.

What tail form *does* buy you: it is trivially convertible to a loop. Look at `sum_tail` and
`sum_loop` — the parameters became the loop variables, the recursive call became the update,
the base case became the loop condition. That transformation is mechanical and always works
for a single tail call. **If your recursion is tail-recursive, just write the loop.**

## 0.7 The mechanical recursion → explicit stack transformation

For non-tail recursion you cannot just write a loop; you must simulate the call stack. The
transformation is mechanical, and worth being able to do on demand — it is the standard
follow-up question after "now do it without recursion".

**Recipe.** Number the recursive call sites `1..k`. A frame becomes a mutable record holding
(a) the arguments, (b) a **program counter** `pc` saying which call site to resume after,
(c) a slot for each child's returned value. Then:

- `pc == 0` → we have not called anyone yet: handle the base case, or push child 1 and set
  `pc = 1`.
- `pc == i` → call site `i` has just returned; store `ret` into slot `i`, then either push
  child `i+1` and set `pc = i+1`, or (if none left) pop and set `ret` to this frame's answer.
- One shared variable `ret` plays the role of the return register.

```python
def depth_iter(root):
    stack = [[root, 0, 0, 0]]      # [node, pc, left_result, right_result]
    ret = 0                        # value produced by the call that just finished
    while stack:
        frame = stack[-1]
        node, pc = frame[0], frame[1]
        if node is None:                   # base case
            stack.pop(); ret = 0; continue
        if pc == 0:                        # before call site 1
            frame[1] = 1
            stack.append([node.left, 0, 0, 0])
        elif pc == 1:                      # call site 1 returned
            frame[2] = ret
            frame[1] = 2
            stack.append([node.right, 0, 0, 0])
        else:                              # call site 2 returned
            frame[3] = ret
            stack.pop()
            ret = 1 + max(frame[2], frame[3])
    return ret
```

Verified equal to `depth_return` on 300 random trees and on a **4,000-node right chain, where
`depth_return` raises `RecursionError` and `depth_iter` returns 4000.**

## 0.8 Python's recursion limit — when it actually bites

`sys.getrecursionlimit()` is **1000** by default. Measured: the deepest `f(n) = 1 + f(n-1)`
that survives is **`f(998)`** — the limit counts *all* frames on the stack, so the few frames
already there (module, test harness) come out of your budget.

This is not a theoretical concern. It bites on:

| Situation | Depth | Bites? |
|---|---|---|
| Balanced BST, n = 10⁵ | ~17 | no |
| **Degenerate/skewed tree**, n = 10⁵ (LC 104, 543 on a sorted-insert BST) | 10⁵ | **yes** |
| Linked list recursion (LC 234 palindrome, up to 10⁵ nodes) | n | **yes** |
| DFS on a grid, 200 × 200 all-land | 40,000 | **yes** |
| Merge sort / quickselect on n = 10⁶ | ~20 | no — depth is log n |
| Naive `fib(40)` | 40 | no — it is *slow*, not deep |

Note the split: **D&C recursions are safe** (depth log n); **linear recursions are not**
(depth n). If your recursion has depth O(n), either convert it (0.7) or raise the limit.

Raising it is not enough on its own — `sys.setrecursionlimit` only moves Python's own
counter; the real C stack can still overflow and **segfault**. The safe form gives the work
its own thread with a bigger C stack:

```python
def deep_sum(n):
    return 0 if n == 0 else n + deep_sum(n - 1)

def run_deep(n):
    out = {}
    def main():
        sys.setrecursionlimit(n + 100)
        out['v'] = deep_sum(n)
    threading.stack_size(64 * 1024 * 1024)     # 64 MB C stack for this thread only
    t = threading.Thread(target=main)
    t.start(); t.join()
    return out['v']
```

Verified: `run_deep(100_000)` returns 5,000,050,000. Two gotchas — `sys.setrecursionlimit` is
**process-global** (it leaks out of the thread), while `threading.stack_size` applies only to
threads started after it is set.

In an interview, say the sentence *"this recursion is O(n) deep, so on the stated constraints
I would convert it to an explicit stack"* and then do it. That is the whole point of 0.7.

---

# Part 1 — Divide-and-conquer as a discipline

## 1.1 Split → solve → combine

D&C is recursion with three extra commitments:

1. **Split** the input into pieces that are a *partition*: disjoint, and together the whole.
2. **Solve** each piece by recursion (leap of faith).
3. **Combine** the pieces' answers into the answer for the whole.

The partition requirement is what separates D&C from general recursion. Because the pieces
are disjoint, **no subproblem is ever solved twice**, so the recursion tree is a *tree* and
not a DAG — and there is nothing to memoise. Verified: merge-sort's recursion on n = 1024
executes exactly **2047 = 2n − 1** calls, one per tree node. Naive `fib(24)` executes
**150,049** calls for **25** distinct arguments — a DAG, and the sign you are in DP land.

## 1.2 The combine step is where the algorithm lives

Split is almost always `mid = (lo+hi)//2`. Solve is a leap of faith. **Everything that makes
a D&C algorithm interesting happens in combine.** The design question is always:

> *What can be true of the whole that is not true of either half?*

The answer names the combine step:

| Problem | What only the whole can have | Combine step |
|---|---|---|
| Sort | elements out of order **across** the split | merge two sorted halves, O(n) |
| Count inversions | a pair with `i` left, `j` right | count during the merge, O(n) |
| LC 493 reverse pairs | a pair with `nums[i] > 2·nums[j]` straddling | two-pointer count *before* merging, O(n) |
| LC 53 max subarray | a subarray **containing the midpoint** | best suffix of left + best prefix of right, O(n) |
| Closest pair of points | a pair with one point each side | scan the strip of width 2δ, O(n) |
| LC 23 merge k lists | nothing — the pieces are independent | merge two sorted lists, O(size) |
| LC 169 majority | nothing new; but a half-winner may lose overall | count both candidates, O(n) |

Now every line of the skeleton is derived rather than memorised:

```python
def solve(lo, hi):                      # CONTRACT: the answer for a[lo..hi]
    if hi - lo + 1 <= BASE:             # smallest case the combine step cannot reach
        return base_answer(lo, hi)
    mid = (lo + hi) // 2                # both halves strictly smaller => termination
    left  = solve(lo, mid)              # leap of faith: correct for lo..mid
    right = solve(mid + 1, hi)          # leap of faith: correct for mid+1..hi
    cross = combine(lo, mid, hi)        # the part NEITHER child could see
    return best_of(left, right, cross)  # exhaustive: every answer is left, right, or cross
```

- `hi - lo + 1 <= BASE` and not `lo == hi`: the base must cover every case the split cannot
  reduce. With `mid = (lo+hi)//2` and `lo < hi`, both `[lo,mid]` and `[mid+1,hi]` are
  non-empty and strictly smaller, so `BASE = 1` suffices — but only because `mid < hi`
  (floor division guarantees it) and `mid >= lo`.
- `solve(lo, mid)` and `solve(mid+1, hi)`: **`mid+1`, not `mid`.** Overlap at `mid` breaks the
  partition (an answer could be double-counted) and, worse, `solve(mid, hi)` with `lo==mid`
  does not shrink → infinite recursion.
- `best_of(left, right, cross)` is only correct if the three cases are **exhaustive**: every
  candidate answer lies entirely left, entirely right, or straddles. That is a proof
  obligation you discharge per problem — it is the whole content of Pattern 4's proof.

## 1.3 Master theorem, with a worked table

For `T(n) = a·T(n/b) + f(n)` with `a ≥ 1`, `b > 1`, let **`c = log_b a`** (the exponent that
counts the leaves: there are `n^c` of them).

1. `f(n) = O(n^(c−ε))` for some ε>0 → `T(n) = Θ(n^c)` — **leaves dominate**.
2. `f(n) = Θ(n^c)` → `T(n) = Θ(n^c · log n)` — **every level costs the same**.
   (Extended: `f(n) = Θ(n^c log^k n)` → `Θ(n^c log^(k+1) n)`.)
3. `f(n) = Ω(n^(c+ε))` and `a·f(n/b) ≤ k·f(n)` for some `k<1` → `T(n) = Θ(f(n))` — **root
   dominates**.

| Recurrence | a | b | c = log_b a | f(n) | Case | T(n) | Seen in |
|---|---|---|---|---|---|---|---|
| `T(n)=T(n/2)+Θ(1)` | 1 | 2 | 0 | Θ(n⁰) | 2 | Θ(log n) | binary search, LC 153 |
| `T(n)=T(n/2)+Θ(n)` | 1 | 2 | 0 | Θ(n) | 3 | **Θ(n)** | quickselect (expected) |
| `T(n)=2T(n/2)+Θ(1)` | 2 | 2 | 1 | Θ(1) | 1 | Θ(n) | count nodes of a tree |
| `T(n)=2T(n/2)+Θ(n)` | 2 | 2 | 1 | Θ(n) | 2 | Θ(n log n) | merge sort, LC 493, LC 53, LC 23 |
| `T(n)=2T(n/2)+Θ(n log n)` | 2 | 2 | 1 | Θ(n log n) | 2-ext (k=1) | Θ(n log²n) | D&C with a sort inside combine |
| `T(n)=2T(n/2)+Θ(n²)` | 2 | 2 | 1 | Θ(n²) | 3 | Θ(n²) | combine dominates |
| `T(n)=3T(n/2)+Θ(1)` | 3 | 2 | 1.585 | Θ(1) | 1 | Θ(n^1.585) | LC 240 quadrant search |
| `T(n)=4T(n/2)+Θ(n)` | 4 | 2 | 2 | Θ(n) | 1 | Θ(n²) | naive matrix multiply (2D) |
| `T(n)=7T(n/2)+Θ(n²)` | 7 | 2 | 2.807 | Θ(n²) | 1 | Θ(n^2.807) | Strassen |
| `T(n)=3T(n/2)+Θ(n)` | 3 | 2 | 1.585 | Θ(n) | 1 | Θ(n^1.585) | Karatsuba (on digit count) |

**Two things the master theorem cannot do**, and both appear constantly:

- **Subtractive recurrences.** `T(n) = T(n−1) + O(1)`, `T(n) = 2T(n−1) + O(1)`,
  `T(n) = T(n−1) + T(n−2) + O(1)` are *not* of the form `aT(n/b)`. Use the recursion tree:
  Θ(n), Θ(2ⁿ), Θ(φⁿ) respectively.
- **Unbalanced splits.** Quickselect's `T(n) = T(n−1) + O(n)` worst case is Θ(n²) while its
  expected case behaves like `T(n) = T(n/2) + O(n)` = Θ(n). The master theorem describes
  neither; you need the probabilistic argument in Pattern 2.

## 1.4 The decision rule, in one paragraph

Write down the recursive calls your definition makes and ask: **do two different call paths
ever reach the same subproblem?** If no → the call graph is a tree → plain D&C, nothing to
memoise. If yes → it is a DAG → memoise (or tabulate), and the complexity becomes *states ×
work per state*, not the recursion-tree count. Part 3 makes this concrete with numbers.

---

# Part 2 — The patterns

---

## Pattern 1 — Sort-and-count: the combine step does the real work

### 1. Intuition, no code

You want to count pairs `(i, j)` with `i < j` that satisfy some order-based condition. Brute
force checks all pairs. Now split the array in half. Every qualifying pair is either entirely
in the left half, entirely in the right half, or has `i` on the left and `j` on the right.
The first two are what the recursive calls hand you. The third is the only new work.

Here is the leverage: you are allowed to **destroy the order within each half**, because once
a pair straddles the split, `i < j` is guaranteed by *which side each element is on* — the
positions inside a half no longer matter. So sort each half. Now counting the straddling
pairs is a merge-like linear scan over two sorted lists instead of a quadratic double loop.

Merge sort is the degenerate case where the count is zero and you only want the sorted output.
Counting inversions is the case where the count falls out of the merge for free. LC 493 is
the case where the count needs its **own** pass before the merge — and that separation is the
whole lesson.

### 2. Recognition — how to spot it in an unseen problem

The pattern is legal when **all** of these hold:

- The answer is a **sum over pairs** (or triples) indexed by position, `i < j`.
- The predicate depends only on the **values** `a[i], a[j]` and their relative *order in the
  array*, not on what lies between them.
- The predicate is **monotone in one argument**: fixing `a[i]`, the set of `a[j]` that qualify
  is a prefix or suffix of the sorted right half. (For LC 493: `x > 2y` ⇔ `y < x/2`, a prefix
  of ascending `R`.)

That last property is what makes the cross-count linear. If it fails you are back to O(n·m)
inside the combine, and the total becomes O(n² ) — no better than brute force.

**Looks applicable, is not:** *LC 42 Trapping Rain Water.* It also sums a per-position
quantity and also has a "left and right" flavour, but the water above index `i` depends on
the **maxima of the whole prefix and suffix**, not on a pairwise predicate — and crucially
the value at `i` is destroyed by sorting a half. You cannot reorder. Use two pointers → **05**.

Also excluded: anything asking for pairs *within a window* (`|i − j| ≤ k`), because a
straddling pair's legality then depends on positions, which sorting destroys. That needs a
BIT / ordered structure → **28**.

### 3. Minimal template, derived from the invariant

Start with the degenerate member of the family, where the count is always zero — **merge sort
itself**. Its invariant is *`merge_sort(a)` returns a sorted permutation of `a`*, and every
line falls out of it:

- `len(a) <= 1` is the base: a 0- or 1-element list is already a sorted permutation of itself,
  and it is the smallest case the split cannot reduce further.
- `mid = len(a) // 2` with `len(a) >= 2` gives `1 <= mid <= len(a)-1`, so **both** halves are
  non-empty and strictly shorter — the termination argument.
- The `while` in `merge` emits the smaller head each time, which is the smallest element not
  yet emitted (both inputs are sorted by the leap of faith) — that is what keeps the output
  sorted.
- `<=` and not `<`: on a tie it takes from the **left**, preserving the original relative order
  of equal elements. That one character is the entire difference between a stable and an
  unstable merge sort, and stability is what makes it usable for multi-key sorting.
- `out.extend(left[i:]); out.extend(right[j:])` — exactly one of these is non-empty, and its
  contents are all ≥ everything already emitted, so appending them in order is correct.

```python
def merge(left, right):
    out = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:        # <= keeps equal elements in original order: stable
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:])               # exactly one of these is non-empty
    out.extend(right[j:])
    return out

def merge_sort(a):
    if len(a) <= 1:                    # 0 or 1 elements: already sorted, nothing to combine
        return a[:]
    mid = len(a) // 2                  # both halves are strictly shorter than a
    return merge(merge_sort(a[:mid]), merge_sort(a[mid:]))
```

**Complexity: O(n log n) time** — `T(n) = 2T(n/2) + Θ(n)`, master case 2, because `merge`
appends each of the `n` elements exactly once. **O(n) space** for the output lists plus
**O(log n)** stack. (Verified correct and stable on 400 random arrays.)

Now the counting version. **Invariant:** *`go(a)` returns `(sorted(a), the number of qualifying
pairs strictly inside a)`.*

Derive the additions:

- The contract has two components because the recursion needs the sorted array (to count
  cheaply) but the caller wants the count. Returning only the count would force a re-sort.
- Base case `len(a) <= 1`: a list of 0 or 1 elements contains no pair `i < j`, so the count is
  `0`, and it is already sorted. This is the smallest case with no split available.
- `cnt = cl + cr` first: the two child counts are pairs entirely inside a half — disjoint from
  each other and from the cross pairs, so they add.
- The cross-count runs on `L` and `R` **already sorted**. For each `x ∈ L` we need
  `|{ y ∈ R : predicate(x, y) }|`. Because `R` ascends and the predicate is monotone, that set
  is a prefix `R[0..j)`. Because `L` ascends, `j` is **non-decreasing as `x` grows** — so `j`
  never resets, and the whole double loop is O(|L| + |R|), not O(|L|·|R|).
- Merge afterwards to restore the contract's first component.

```python
def sort_count(a):
    """Return (sorted copy of a, #pairs i<j with a[i] > a[j])."""
    if len(a) <= 1:
        return a[:], 0
    mid = len(a) // 2
    L, cl = sort_count(a[:mid])
    R, cr = sort_count(a[mid:])
    out, cross = [], 0
    i = j = 0
    while i < len(L) and j < len(R):
        if L[i] <= R[j]:
            out.append(L[i]); i += 1
        else:
            cross += len(L) - i        # L is sorted: L[i], L[i+1], ... all beat R[j]
            out.append(R[j]); j += 1
    out.extend(L[i:]); out.extend(R[j:])
    return out, cl + cr + cross
```

That version fuses counting into the merge, which works **only** when the predicate is exactly
the merge comparison (`a[i] > a[j]`). It does not generalise, which is why LC 493 splits them.

### 4. Worked example — LC 493 Reverse Pairs (Hard)

**a. Statement.** Given `nums`, return the number of *reverse pairs*: indices `(i, j)` with
`i < j` and `nums[i] > 2 * nums[j]`. Constraints: `1 ≤ n ≤ 5·10⁴`, `−2³¹ ≤ nums[i] ≤ 2³¹−1`.

The constraints do the talking: `n = 5·10⁴` makes n² = 2.5·10⁹ — too slow — while n log n ≈
7.8·10⁵ is trivial. And **the values can be negative**, which kills at least two "clever"
shortcuts (see mistakes).

**Thought process — what actually goes through your head, in order:**

1. *"Count pairs `(i, j)` with `i < j` and a value predicate."* The answer is a sum over
   **ordered** pairs, and `n = 5·10⁴` puts n² at 2.5·10⁹ — dead. So whatever I write must
   touch each element about log n times, not n times. I also read `−2³¹ ≤ nums[i] ≤ 2³¹−1`
   and note the values can be **negative**, which rules out anything keyed on value buckets
   or any "skip the negatives" shortcut.
2. *First idea: sort the whole array and two-pointer it.* Tempting, because the predicate
   `x > 2y` is exactly the kind of thing a two-pointer sweep over a sorted array eats. Killed
   immediately: sorting the whole array destroys `i < j`, and `i < j` is half the predicate.
   `[3,1]` has one reverse pair and `[1,3]` has none — same multiset, different answer. Any
   move that reorders the *whole* array throws away the only thing that distinguishes them.
3. *Second idea: sort only **half** of it.* Here is the observation that rescues idea 1. If I
   split the array at a midpoint and only ever pair an `i` from the left with a `j` from the
   right, then `i < j` is already forced by **which side each element is on**. Positions
   *inside* a half stop mattering, so I am free to sort each half — the constraint I was
   afraid of losing is preserved by the split itself. Now "how many `y` in the right half
   satisfy `x > 2y`" is a prefix length in a sorted list, and since `x` only grows as I walk
   ascending `L`, the prefix only grows: one monotone pointer, O(n) for the whole combine.
4. *The pattern fires:* "count pairs `i<j`" + "the predicate depends only on the two values"
   = **sort-and-count**, `answer(a) = answer(L) + answer(R) + cross(L,R)`. One more wrong
   turn to burn before it is right, though: I reach for the inversion trick I already know
   and count inside the merge with `cnt += len(L) - i`. On `[1,3,2,3,1]` that returns **4**
   instead of 2 — because the merge branches on `L[i] > R[j]` and my predicate is
   `L[i] > 2·R[j]`, a *different* threshold. The count needs its own pass over the sorted
   halves, **before** the merge. That separation is the whole lesson of this problem.

**b. Brute force.**

```python
sum(1 for i in range(n) for j in range(i + 1, n) if nums[i] > 2 * nums[j])
```
O(n²) time — every ordered pair is examined once — O(1) space. TLE at n = 5·10⁴.

**c. The key observation.** For a pair with `i` in the left half and `j` in the right half,
`i < j` holds automatically. Therefore the *positions within each half are irrelevant to
this pair's legality*, and we are free to sort each half. Once sorted, "how many `y` in the
right half satisfy `x > 2y`" is a prefix-length query answered by a monotone pointer.

**d. Derivation.** Partition the pairs by where their endpoints fall:
`answer(a) = answer(left) + answer(right) + cross(left, right)`.
The two recursive terms come from the leap of faith. For `cross`, sort both halves (allowed by
(c)), then walk `x` through ascending `L` while advancing `j` over `R` for as long as
`x > 2·R[j]`. Since `x` only increases and the threshold `x/2` only increases, `j` only
increases — one pass. Finally merge `L` and `R` so the parent gets a sorted array, restoring
the contract.

**Why counting must happen before merging:** during the merge you emit elements in the *global*
sorted order and lose track of which side each came from. The inversion trick works only
because the merge comparison `L[i] <= R[j]` *is* the predicate. Here the predicate is
`L[i] > 2·R[j]`, a different threshold, so it needs its own pass.

**e. Dry run** on `nums = [1, 3, 2, 3, 1]` (answer 2). `mid = len//2`, so `[1,3,2,3,1]` splits
into `[1,3]` and `[2,3,1]`.

| # | Call `a` | `L` (sorted) | `R` (sorted) | cross-count pass | cross | child sum | total | merged |
|---|---|---|---|---|---|---|---|---|
| 1 | `[1,3]` | `[1]` | `[3]` | x=1: 1 > 6? no → j=0 | 0 | 0 | 0 | `[1,3]` |
| 2 | `[3,1]` | `[3]` | `[1]` | x=3: 3 > 2? yes → j=1 | 1 | 0 | 1 | `[1,3]` |
| 3 | `[2,3,1]` | `[2]` | `[1,3]` | x=2: 2 > 2? no → j=0 | 0 | 1 | 1 | `[1,2,3]` |
| 4 | `[1,3,2,3,1]` | `[1,3]` | `[1,2,3]` | x=1: 1>2? no → j=0; x=3: 3>2? yes → j=1; 3>4? no | 1 | 1 | **2** | `[1,1,2,3,3]` |

The two pairs are `(3, 1)` at indices (1,4) — found in row 4 — and `(3, 1)` at indices (3,4) —
found in row 2. Neither is found by the other call: that is the partition working.

**f. Final code** (executed; matches brute force on 500 random arrays including negatives).

```python
def reversePairs(nums):
    def go(a):
        if len(a) <= 1:
            return a[:], 0                       # no pair exists inside a 1-element list
        mid = len(a) // 2
        L, cl = go(a[:mid])
        R, cr = go(a[mid:])
        cnt = cl + cr
        j = 0                                    # count first, on the SORTED halves
        for x in L:                              # L ascending -> the valid prefix of R grows
            while j < len(R) and x > 2 * R[j]:
                j += 1
            cnt += j
        out = []                                 # then merge
        i = k = 0
        while i < len(L) and k < len(R):
            if L[i] <= R[k]:
                out.append(L[i]); i += 1
            else:
                out.append(R[k]); k += 1
        out.extend(L[i:]); out.extend(R[k:])
        return out, cnt
    return go(nums)[1]
```

**g. Complexity.** Time **O(n log n)**: `T(n) = 2T(n/2) + O(n)` — the count pass is O(|L|+|R|)
because `j` is monotone and never resets, and the merge is O(|L|+|R|) because each element is
appended exactly once; master theorem case 2. Space **O(n)**: the slices allocate O(n) per
level but each level's slices are freed before the parent's merge, so the peak is O(n) live
data plus **O(log n)** stack depth. (An index-based version that sorts in place inside one
scratch buffer is O(n) auxiliary total and is what you would write in C++.)

### 5. Correctness / invariant proof

*Claim:* `go(a)` returns `(sorted(a), R(a))` where `R(a)` is the number of reverse pairs
inside `a`.

*Base case:* `len(a) ≤ 1`. There is no pair `i < j`, so `R(a) = 0`; a list of ≤1 element is
sorted. ✓

*Inductive step:* assume the claim for all shorter lists. Let `A = a[:mid]`, `B = a[mid:]`,
both strictly shorter (because `1 ≤ mid < len(a)` when `len(a) ≥ 2`). Every reverse pair
`(i,j)` of `a` falls into exactly one of three classes: both endpoints in `A`; both in `B`;
`i` in `A` and `j` in `B`. (`i` in `B` and `j` in `A` is impossible since `i < j`.) These
classes are **disjoint** and **exhaustive**, so `R(a) = R(A) + R(B) + C` where `C` counts the
straddling pairs. By induction the recursive calls give `R(A)`, `R(B)` and sorted `L`, `R`.

For `C`: a straddling pair is determined by *which* element of `A` and *which* of `B` it uses
(their relative index order is forced), so `C = Σ_{x∈A} |{y ∈ B : x > 2y}|` — a quantity
invariant under permuting `A` and `B`. Hence computing it from the sorted `L`, `R` is valid.
For fixed `x`, `{y ∈ R : 2y < x}` is a prefix of `R` because `R` ascends. The loop's invariant
is *`j` = length of that prefix for the current `x`*: it is restored by advancing `j` while
`x > 2R[j]` and never needs to decrease, because `x` is non-decreasing across iterations of
`for x in L` and the prefix length is non-decreasing in `x`. So `cnt += j` adds exactly
`|{y : x > 2y}|` per `x`. ✓

The merge returns a sorted permutation of `L + R` = a permutation of `a` (standard merge
argument: at each step the smallest unemitted element is emitted). ✓

### 6. Common mistakes, with concrete counterexamples

**M1 — Counting inside the merge loop.** Reusing the inversion trick `cnt += len(L) - i` when
the predicate is `x > 2y`:

```python
if L[i] <= R[j]: out.append(L[i]); i += 1
else:            cnt += len(L) - i; out.append(R[j]); j += 1   # WRONG for this predicate
```
Input `[1,3,2,3,1]` → **wrong output 4**, right answer **2**. (Verified.) The merge branch
triggers when `L[i] > R[j]`, which is a *different* condition from `L[i] > 2·R[j]`.

**M2 — `x > 2*R[j]` written as `x/2 > R[j]`.** With integers, `nums = [1, 1]`: `1 > 2*1` is
False (0 pairs, correct), but if you write `x // 2 > y` you get `0 > 1` = False — fine here —
while `[3, 1]` gives `3 > 2` True (1 pair, correct) versus `3//2 = 1 > 1` False (0 pairs,
**wrong**). Never divide; multiply.

**M3 — Assuming non-negative values.** Any shortcut like "skip when `R[j] < 0`" is wrong:
`nums = [-5, -5]` has `−5 > 2·(−5) = −10`, so the answer is **1**, not 0. (Verified.)

**M4 — Overflow thinking.** `2 * nums[j]` can reach 2³² in other languages. Python integers
are unbounded, so this is a non-issue here — but say it out loud in an interview, because the
interviewer is checking whether you noticed.

**M5 — Slicing in the inner loop.** Recomputing `a[:mid]` inside a loop, or passing slices
where indices would do, silently adds an O(n) factor per level. The version above slices once
per call, which is already O(n) per level — acceptable — but slicing per *comparison* is not.

### 7. Interview variations

- **Count inversions instead** (`nums[i] > nums[j]`): the fused version in section 3, O(n log n).
- **`nums[i] > k·nums[j]` for arbitrary k**, or `nums[i] − nums[j] > k`: same code, the
  monotone-prefix argument only needs the predicate to be monotone in `y`.
- **LC 315 Count of Smaller Numbers After Self** — same decomposition, but the answer is
  *per index*, so you must carry original indices through the sort and accumulate into an
  array rather than a scalar.
- **LC 327 Count of Range Sum** — apply the same machinery to the prefix-sum array with
  predicate `lower ≤ P[j] − P[i] ≤ upper`; the cross-count now needs **two** monotone pointers.
- **Streaming / online** ("report the inversion count after each insertion") — merge sort is
  offline. Switch to a BIT over compressed values → **28**.
- **Ask for the sorted array too** — free, you are already computing it.

### 8. Practice problems — no solutions

*Entry ticket:* 912 Sort an Array · 88 Merge Sorted Array · 148 Sort List
*Core:* 493 Reverse Pairs · 315 Count of Smaller Numbers After Self · 327 Count of Range Sum
*Stretch:* 1649 Create Sorted Array through Instructions · 2426 Number of Pairs Satisfying Inequality

---

## Pattern 2 — Partition-and-discard: quickselect

### 1. Intuition, no code

Sorting gives you the k-th largest, but it computes n−1 other facts you did not ask for. The
observation that saves you: **one partition step tells you the exact final position of one
element** — after partitioning around a pivot, the pivot sits at the index it would occupy in
the fully sorted array, everything smaller is to its left, everything larger to its right.

Compare that index to the one you want. If they match, you are done. If the target is to the
right, *every element left of the pivot, and the pivot itself, is irrelevant* — you discard
them and recurse on one side only.

That "one side only" is what makes it different from merge sort. Merge sort's recurrence is
`2T(n/2) + O(n)` = O(n log n); quickselect's is `T(n/2) + O(n)`, and the geometric series
`n + n/2 + n/4 + … < 2n` collapses to **O(n)**. The whole speedup lives in the discarded half.

### 2. Recognition

Legal when:
- You need an **order statistic** (k-th largest/smallest, median, "top k" as a *set*) rather
  than a full ordering.
- You are allowed to **reorder the input** (or to copy it).
- The comparison is a total order.

Signals: "k-th largest", "median", "top k elements" *when the output order does not matter*.

**Looks applicable, is not:** *LC 703 Kth Largest Element in a Stream.* Quickselect needs the
whole array in hand; a stream has no "whole array", and re-running quickselect per query is
O(n) per element = O(n²). Use a size-k min-heap → **13**. Likewise *LC 347 Top K Frequent* is
quickselect-able on the frequency array, but if the problem wants them **in sorted order**,
you still pay a `k log k` sort afterwards.

Also: if you need **all** of the top k *in order*, `heapq.nlargest(k, a)` is O(n log k) and
much simpler; quickselect wins only when you want the k-th value or an unordered top-k.

### 3. Minimal template, derived from the invariant

**Invariant (partition):** after `p = partition(a, lo, hi)`, `a[p]` holds the pivot value and
`a[lo..p−1] < a[p] ≤ a[p+1..hi]`. Therefore **`p` is the pivot's final sorted index within
`a[lo..hi]`** — nothing outside `[lo,hi]` is touched, so the index is absolute.

**Invariant (search):** *the element with final sorted index `target` lies in `a[lo..hi]`.*

Derivations:
- `target = len(a) - k` because the k-th **largest** is the (n−k)-th smallest, 0-indexed.
- `if p == target: return a[p]` — the partition invariant says `a[p]` is final.
- `if p < target: lo = p + 1` — `p+1` and not `p`, because `a[p]` is now known *not* to be the
  answer and leaving it in the range would allow a non-shrinking recursion.
- `while lo < hi` and `return a[lo]` — when the range is a single element, that element's
  index must be `target` (the search invariant), so it is the answer without partitioning.
- Random pivot: without it, an adversarial (or merely *sorted*) input makes every partition
  split off one element, giving `T(n) = T(n−1) + O(n)` = Θ(n²).

```python
def partition(a, lo, hi):
    """Put a random pivot at its final sorted index p and return p.
    Loop invariant: a[lo:i] < pivot and a[i:j] >= pivot."""
    r = random.randint(lo, hi)
    a[r], a[hi] = a[hi], a[r]
    pivot = a[hi]
    i = lo
    for j in range(lo, hi):
        if a[j] < pivot:
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi] = a[hi], a[i]
    return i

def findKthLargest(nums, k):
    a = list(nums)                 # never mutate the caller's list
    target = len(a) - k            # kth largest == index len-k in ascending order
    lo, hi = 0, len(a) - 1
    while lo < hi:
        p = partition(a, lo, hi)
        if p == target:
            return a[p]
        if p < target:
            lo = p + 1             # a[p] is final and left of target: recurse right only
        else:
            hi = p - 1
    return a[lo]
```

The loop is the tail-recursion of section 0.6 already converted — there is exactly one
recursive call, in tail position, so a loop is strictly better (O(1) stack).

### 4. Worked example — LC 215 Kth Largest Element in an Array (Medium)

**a. Statement.** Return the k-th largest element (by value, duplicates count) of `nums`.
Constraints: `1 ≤ k ≤ n ≤ 10⁵`, `−10⁴ ≤ nums[i] ≤ 10⁴`. *"Can you solve it without sorting?"*

Note `−10⁴ ≤ nums[i] ≤ 10⁴`: only 20,001 distinct values for up to 10⁵ elements, so
**duplicates are guaranteed to be dense**. That single line is why the 3-way version below
matters, and why a naive Lomuto partition can be made to look bad.

**Thought process — what actually goes through your head, in order:**

1. *"k-th largest", duplicates count, and an explicit "can you solve it without sorting?".*
   `n ≤ 10⁵` means `sorted(nums)[-k]` passes comfortably — so the question is not about
   passing, it is about whether I know the order-statistic method. I also read the value
   range: `−10⁴ ≤ nums[i] ≤ 10⁴` is only 20,001 distinct values for up to 10⁵ elements, so
   **duplicates are dense by construction**. I file that away; it decides which partition I
   write.
2. *First idea: a max-heap, pop k times.* I like it for about five seconds. `heapify` is
   O(n), then k pops at O(log n) — great when k is small. Then I check the constraint:
   `1 ≤ k ≤ n`, so k can be **n**, and the whole thing is O(n log n) — exactly the sort I was
   asked to beat. The size-k min-heap variant is O(n log k), better but still not linear, and
   it costs O(k) space. Rejected: neither beats the brute force in the regime that matters.
3. *Second idea: stop ordering things I was not asked about.* I do not need the array sorted;
   I need **one position filled**. A single partition pass around a pivot puts that pivot at
   the index it would occupy in the sorted array — and that tells me which side the target
   index is on, so the other side can be thrown away *unordered, forever*. The cost is
   `n + n/2 + n/4 + … < 2n`: expected linear, and the whole speedup lives in the half I never
   look at again.
4. *The pattern fires:* cue is "k-th largest / median / top k as a set" **plus** "I am allowed
   to reorder the input" = **partition-and-discard**. Two things I now fix on purpose rather
   than discover in a TLE. First, the pivot must be **random** — with `a[hi]` fixed, sorted
   input degrades to Θ(n²). Second, the note from step 1 pays off: with duplicates that
   dense, a two-way Lomuto partition puts every pivot at one end on inputs like `[7]*n`
   (199,990,000 comparisons versus 20,000), so I reach for the **3-way** partition up front.

**b. Brute force.** `sorted(nums)[-k]` — O(n log n) time (Timsort), O(n) space. Perfectly
acceptable as a first answer; say it, then improve it.

**c. The key observation.** One partition pass fixes one element's final position and tells
you which side the answer is on. So you never need to order the side you discard.

**d. Derivation.** Convert "k-th largest" to the 0-indexed ascending position
`target = n − k`. Maintain the invariant "the element at final index `target` is inside
`a[lo..hi]`". Partition; the returned `p` is a final index; compare and shrink to one side.
Repeat until the range is a singleton.

**e. Dry run** on `nums = [3,2,1,5,6,4]`, `k = 2` → `target = 6 − 2 = 4`. (Pivot fixed to the
last element so the trace is reproducible; the shipped code randomises it.)

| step | lo | hi | pivot | array after partition | p | decision |
|---|---|---|---|---|---|---|
| 1 | 0 | 5 | 4 | `[3, 2, 1, 4, 6, 5]` | 3 | `p < target` → `lo = 4` |
| 2 | 4 | 5 | 5 | `[3, 2, 1, 4, 5, 6]` | 4 | `p == target` → **return 5** |

Second trace, `nums = [7,10,4,3,20,15]`, `k = 3` → `target = 3`:

| step | lo | hi | pivot | array after partition | p | decision |
|---|---|---|---|---|---|---|
| 1 | 0 | 5 | 15 | `[7, 10, 4, 3, 15, 20]` | 4 | `p > target` → `hi = 3` |
| 2 | 0 | 3 | 3 | `[3, 10, 4, 7, 15, 20]` | 0 | `p < target` → `lo = 1` |
| 3 | 1 | 3 | 7 | `[3, 4, 7, 10, 15, 20]` | 2 | `p < target` → `lo = 3` |
| — | 3 | 3 | — | — | — | `lo == hi` → **return 10** |

**f. Final code** — the two-way version above, plus the 3-way version you should reach for
when duplicates are dense (both verified on 600 random arrays each, including arrays drawn
from only 7 distinct values):

```python
def findKthLargest3(nums, k):
    a = list(nums)
    target = len(a) - k
    lo, hi = 0, len(a) - 1
    while True:
        if lo == hi:
            return a[lo]
        pivot = a[random.randint(lo, hi)]
        lt, i, gt = lo, lo, hi     # a[lo:lt] < p , a[lt:i] == p , a[gt+1:hi+1] > p
        while i <= gt:
            if a[i] < pivot:
                a[lt], a[i] = a[i], a[lt]; lt += 1; i += 1
            elif a[i] > pivot:
                a[i], a[gt] = a[gt], a[i]; gt -= 1
            else:
                i += 1
        if target < lt:
            hi = lt - 1
        elif target > gt:
            lo = gt + 1
        else:
            return a[target]       # target landed inside the block of pivot-equal values
```

**g. Complexity.**

- **Expected O(n).** Call a pivot *good* if it lands in the middle half of the range; then it
  leaves at most `3/4` of the range, and a uniformly random pivot is good with probability
  ≥ 1/2. Divide the run into **phases**: phase `j` lasts while the range size is in
  `((3/4)^(j+1)·n, (3/4)^j·n]`. Each partition inside phase `j` costs at most `c·(3/4)^j·n`,
  and the expected number of partitions before a good pivot ends the phase is ≤ 2. So the
  expected cost of phase `j` is ≤ `2c·(3/4)^j·n`, and summing over all phases gives
  `2cn · Σ_j (3/4)^j = 8cn` = **O(n)**. The point is the *geometric* shrinkage: work per level
  falls by a constant factor, so the series converges and the **first level dominates**.
- **Worst case O(n²)**: if every pivot is the min or max, `T(n) = T(n−1) + O(n)` = Θ(n²).
  With a random pivot this has probability ~`2/n!`-ish and is not adversarially reachable;
  with a *fixed* pivot it is reachable by sorted input.
- **Space O(1)** auxiliary beyond the input copy — the loop replaced the recursion.

The constant depends on the partition scheme; measure it rather than quoting one. Measured
here (n = 20,000, comparisons counted):

| Variant | Input | Comparisons | Versus |
|---|---|---|---|
| Lomuto, random pivot | all distinct, k = n/2 | **93,872** | ≈ 4.7n |
| Lomuto, random pivot | **all equal** (`[7]*n`) | **199,990,000** | ≈ n²/2 = 200,000,000 |
| 3-way, random pivot | all distinct, k = n/2 | **53,907** | ≈ 2.7n |
| 3-way, random pivot | **all equal** | **20,000** | exactly one pass |
| Lomuto, **last-element** pivot, n = 5000 | already **sorted**, k = n (the minimum) | **12,497,500** | ≈ n²/2 |
| Lomuto, random pivot, n = 5000 | same input | **9,813** (mean of 20) | ≈ 2n |

### 5. Correctness / invariant proof

*Partition.* Before the loop, `a[lo:i]` and `a[i:j]` are empty — the invariant
`a[lo:i] < pivot ≤ a[i:j]` holds vacuously. Each iteration inspects `a[j]`: if `a[j] < pivot`
it swaps `a[i] ↔ a[j]` (moving a small element into the `< pivot` block and an element that
was `≥ pivot` — or `a[j]` itself when `i == j` — into the `≥` block) and increments both, so
the invariant is restored; otherwise it only increments `j`, extending the `≥` block. At loop
end `j == hi`, so `a[lo:i] < pivot ≤ a[i:hi]`. The final swap puts the pivot at index `i`, and
since everything left is `<` and everything right is `≥`, index `i` is exactly the pivot's
position in any sorted arrangement of `a[lo..hi]`. ∎

*Search.* Invariant: *the element whose final sorted index is `target` lies in `a[lo..hi]`.*
True initially (`lo=0, hi=n−1`). After a partition returning `p`: if `p == target` we return
`a[p]`, correct by the partition invariant. If `p < target`, the answer cannot be at `p` (that
slot is taken by the pivot) nor at any index `< p` (those are all final-position-`< p`), so it
lies in `[p+1, hi]` — the invariant holds for the new range, which is strictly smaller.
Symmetrically for `p > target`. Since the range shrinks by at least one element per iteration,
the loop terminates; when `lo == hi` the invariant forces `lo == target`. ∎

*Why discarding is safe* is exactly the partition invariant: `a[p]` is **final**, so it and
everything on the wrong side of it are provably not the answer. No other pivot rule gives you
that — this is why "partition" and not "any split" is the operation.

### 6. Common mistakes, with concrete counterexamples

**M1 — Fixed pivot.** `pivot = a[hi]` with no randomisation. Input `list(range(5000))`
(sorted) with `k = 5000` (the minimum): **12,497,500 comparisons** versus **9,813** for a
random pivot. Same answer, 1,270× the work — a TLE, not a wrong answer, which makes it harder
to spot.

**M2 — Two-way partition on dense duplicates.** `[7]*20000` with Lomuto: **199,990,000**
comparisons (Θ(n²)) because every pivot lands at one end. LC 215's value range
(`−10⁴..10⁴` with n up to 10⁵) makes this a realistic input. Fix: 3-way partition.

**M3 — `lo = p` instead of `lo = p + 1`.** Range never shrinks when `p == lo` → infinite loop.
Input `[1, 2]`, `k = 1`: `target = 1`; if the pivot lands at `p = 0` you set `lo = 0` again and
spin forever.

**M4 — `target = k` or `target = k - 1`.** Off-by-one between "k-th largest" and the ascending
index. `[3,2,1,5,6,4], k=2` → correct `target = 4` gives **5**; using `target = k − 1 = 1`
gives **2** (the 2nd *smallest*).

**M5 — Mutating the caller's list.** `findKthLargest` without `a = list(nums)` reorders the
input. LeetCode does not care; a code reviewer does, and follow-up questions ("now also return
the original index") become impossible.

**M6 — Claiming O(n) worst case.** It is expected O(n), worst case O(n²). The deterministic
median-of-medians pivot gives worst-case O(n) with a constant so large (~10n) it is never used
in practice — but naming it is the correct answer to "can you make it worst-case linear?"

### 7. Interview variations

- **Return the top k as a set** — stop after the partition that places `target`; `a[target:]`
  is exactly the top k, unordered, in O(n) expected.
- **Median of an array** — `k = (n+1)//2`; for an even-length median run it twice or take
  `max(a[:target])` after partitioning.
- **k-th smallest** — `target = k − 1`.
- **k-th largest in a stream** → size-k min-heap, O(log k) per element → **13**.
- **k-th largest of two sorted arrays / median of two sorted arrays (LC 4)** — a different
  D&C: binary search on the split point of the shorter array, O(log min(m,n)) → **08**.
- **Worst-case linear** — median of medians (BFPRT): pivot = median of the medians of groups
  of 5, guaranteeing a 30/70 split, `T(n) = T(n/5) + T(7n/10) + O(n)` = O(n) because
  `1/5 + 7/10 < 1`.
- **Immutable input** — copy first (O(n) space), or use a heap.

### 8. Practice problems — no solutions

*Entry ticket:* 912 Sort an Array · 215 Kth Largest Element in an Array
*Core:* 347 Top K Frequent Elements · 973 K Closest Points to Origin · 75 Sort Colors (the 3-way partition itself)
*Stretch:* 4 Median of Two Sorted Arrays · 324 Wiggle Sort II · 1985 Find the Kth Largest Integer in the Array

---

## Pattern 3 — Binary search: divide-and-conquer with one surviving branch

### 1. Intuition, no code

Binary search is D&C with `a = 1`: you split, you prove the answer cannot be in one half, you
discard it, and there is **nothing to combine**. That is why its recurrence is
`T(n) = T(n/2) + O(1)` = O(log n) rather than O(n log n) — no combine cost, one branch.

The mental shift that makes rotated/unsorted variants tractable: binary search does not need
a *sorted* array. It needs a **decidable discard rule** — a test, computable in O(1) from
`mid`, that proves the answer is not in one of the two halves. Sortedness is just the most
common way to get such a test.

### 2. Recognition

Legal when you can answer, for an arbitrary `mid`: *"can I prove, in O(1), that the answer is
not in `[lo, mid]`, or not in `[mid+1, hi]`?"* If yes → binary search. Signals: sorted input;
a monotone predicate ("the first index where `f` becomes true"); "O(log n) required".

**Looks applicable, is not:** *LC 162 Find Peak Element* on a *plateau* input, and more sharply
*"find the minimum of an array with duplicates"* (LC 154). With `nums = [1,1,1,0,1]`,
`nums[mid] == nums[hi] == 1` gives you **no** information about which side the drop is on —
the O(1) discard rule does not exist and the worst case degrades to O(n). Duplicates are
exactly what breaks the discard proof.

Full treatment of binary-search skeletons lives in **08**; this section is only about the
D&C framing and the discard proof.

### 3. Minimal template, derived from the invariant

**Invariant:** *the answer is somewhere in `nums[lo..hi]`.*

- `while lo < hi` (not `<=`): the loop exists to *shrink* the range; when `lo == hi` the
  invariant already names the answer. With `<=` and an update of `hi = mid`, the iteration
  `lo == hi == mid` sets `hi = mid` again → infinite loop.
- `mid = (lo + hi) // 2` floors, so `lo ≤ mid < hi` whenever `lo < hi`. Therefore `hi = mid`
  strictly decreases `hi`, and `lo = mid + 1` strictly increases `lo`. **Both branches make
  progress** — this is the termination proof, and it is why the floor matters.
- The two updates must be `mid + 1` and `mid` (not `mid − 1` and `mid`): the branch that keeps
  `mid` as a candidate must not exclude it.

```python
def findMin(nums):
    """Invariant: the minimum is somewhere in nums[lo..hi]."""
    lo, hi = 0, len(nums) - 1
    while lo < hi:                 # stop when the range holds exactly one candidate
        mid = (lo + hi) // 2       # floor => mid < hi, so 'hi = mid' always makes progress
        if nums[mid] > nums[hi]:
            lo = mid + 1           # the wrap point is strictly right of mid
        else:
            hi = mid               # nums[mid] <= nums[hi]: min is at mid or left of it
    return nums[lo]
```

### 4. Worked example — LC 153 Find Minimum in Rotated Sorted Array (Medium)

**a. Statement.** `nums` is a sorted array of **distinct** integers rotated between 1 and n
times. Return the minimum. Constraints: `1 ≤ n ≤ 5000`, all values unique, must run in
O(log n).

"All values unique" is load-bearing — LC 154 drops it and the O(log n) bound with it.

**Thought process — what actually goes through your head, in order:**

1. *Sorted, then rotated, all values **distinct**, and O(log n) is demanded.* `min(nums)` is
   one line and correct, so the only thing ruling it out is the required complexity — which
   is the statement telling me outright that the intended solution is a binary search. The
   word "distinct" gets underlined: a constraint stated that explicitly is load-bearing, and
   I want to know which step depends on it.
2. *First idea: binary search comparing `nums[mid]` to `nums[lo]`.* This is the natural
   reflex — "if the left part is ascending, the wrap must be on the right, so go right".
   I write it and then test it on `[2,3,4,5,1]`: `mid = 2`, `nums[mid] = 4 > nums[lo] = 2`,
   so I move `lo` right and **discard the half containing the 1** → output **5**, answer 1.
   The failure is specific and worth naming: on an already-sorted range `nums[mid] > nums[lo]`
   is *also* true, so the test cannot distinguish "the wrap is right of mid" from "there is no
   wrap here at all". It is not decisive, so it is not a discard rule.
3. *Second idea: anchor on `nums[hi]` instead.* Now the test decides in both directions. The
   range is at most two ascending runs. If `nums[mid] > nums[hi]`, `mid` cannot be in the same
   run as `hi` (a run ascends), so `mid` is in the first run, `hi` in the second, and the run
   boundary — the minimum — is strictly in `(mid, hi]`. Otherwise `mid` and `hi` are in one
   run, nothing after `mid` is smaller, and the minimum is in `[lo, mid]`. No degenerate case,
   because the right end is the one the rotation moves relative to. *This* is where "distinct"
   is spent: with duplicates, `nums[mid] == nums[hi]` gives me nothing (LC 154).
4. *The pattern fires:* I never needed a sorted array — I needed a **test, computable in O(1)
   at an arbitrary `mid`, that proves the answer is not in one half**. Cue: "O(log n)
   required" on an input that is not sorted. Last thing I settle before typing: `mid` is still
   a candidate in the second case, so the update is `hi = mid`, not `hi = mid − 1` — and that
   forces `while lo < hi` with a **floored** `mid`, or `mid == hi` and the range stops
   shrinking.

**b. Brute force.** `min(nums)` — O(n), one scan. Correct, and rejected by the O(log n)
requirement.

**c. The key observation.** Compare `nums[mid]` to `nums[hi]`, the **right end**, not to
`nums[lo]`. The array is two ascending runs; the minimum starts the second run. If
`nums[mid] > nums[hi]`, then `mid` is in the *first* run and the wrap happens after `mid`, so
the minimum is in `(mid, hi]`. Otherwise `mid` is in the same ascending run as `hi` (or the
range is un-rotated), so everything after `mid` is larger and the minimum is in `[lo, mid]`.

**d. Derivation.** Both cases give an O(1) discard proof, so the invariant "the minimum is in
`[lo,hi]`" is maintained by `lo = mid+1` and `hi = mid` respectively. The range strictly
shrinks each iteration, so the loop terminates with `lo == hi`, and the invariant says that
single element is the minimum.

**e. Dry run** on `nums = [4,5,6,7,0,1,2]`:

| step | lo | hi | mid | `nums[mid]` | `nums[hi]` | test | action |
|---|---|---|---|---|---|---|---|
| 1 | 0 | 6 | 3 | 7 | 2 | 7 > 2 ✓ | `lo = 4` |
| 2 | 4 | 6 | 5 | 1 | 2 | 1 > 2 ✗ | `hi = 5` |
| 3 | 4 | 5 | 4 | 0 | 1 | 0 > 1 ✗ | `hi = 4` |
| — | 4 | 4 | — | — | — | `lo == hi` | **return `nums[4]` = 0** |

**f. Final code** — the template above; verified on **every** rotation of every array of size
1..11 plus 2000 random rotated arrays.

**g. Complexity.** Time **O(log n)**: `T(n) = T(n/2) + O(1)`; the range halves each iteration
because `mid` is the midpoint and both updates cross it. Space **O(1)**: two indices, no
recursion.

### 5. Correctness / invariant proof

*Invariant:* `min(nums)` occurs at some index in `[lo, hi]`.

*Initialisation:* trivially true for `[0, n−1]`.

*Maintenance.* Write `m = nums[mid]`, `h = nums[hi]`.
- **Case `m > h`.** The subarray `nums[lo..hi]` consists of at most two ascending runs. If
  `mid` were in the same run as `hi`, then `m ≤ h` (the run ascends) — contradiction. So `mid`
  is in the first run and `hi` in the second; the run boundary — where the minimum sits — is
  at an index in `(mid, hi]`. Discarding `[lo, mid]` is safe. ✓
- **Case `m ≤ h`.** Either the whole range `[mid, hi]` is one ascending run (then `nums[mid]`
  is the smallest of that stretch, and any smaller element is at an index `< mid`, so the min
  is in `[lo, mid]`), or the wrap lies strictly inside `(mid, hi)` — impossible, because then
  `nums[hi]` would belong to the second run and `nums[mid]` to the first, forcing `m > h`.
  So discarding `(mid, hi]` is safe. ✓ (Distinctness rules out the tie case where `m == h` but
  the wrap is on the right.)

*Termination:* each branch strictly shrinks `hi − lo`, which is a non-negative integer.

*Postcondition:* `lo == hi` and the minimum is in `[lo, hi]` ⇒ it is `nums[lo]`. ∎

### 6. Common mistakes, with concrete counterexamples

**M1 — Comparing against `nums[lo]` instead of `nums[hi]`.**
```python
if nums[mid] > nums[lo]: lo = mid + 1
else:                    hi = mid
```
Input `[2,3,4,5,1]` → **wrong output 5**, right answer **1**. (Verified.) The reason: on an
already-sorted range `nums[mid] > nums[lo]` is true, which discards the half containing the
minimum. Anchoring on `hi` has no such degenerate case.

**M2 — `while lo <= hi` with `hi = mid`.** When `lo == hi == mid`, `hi = mid` is a no-op →
infinite loop. Pair `<=` with `hi = mid - 1` (a *closed*-interval search), or `<` with
`hi = mid`. Never mix.

**M3 — `mid = (lo + hi + 1) // 2` with `hi = mid`.** The ceiling makes `mid == hi` possible,
so `hi = mid` stops shrinking → infinite loop. Ceiling belongs with `lo = mid`, floor with
`hi = mid`.

**M4 — Reusing this code for LC 154 (duplicates allowed).** `[1,1,1,0,1]`: at `lo=0, hi=4`,
`mid=2`, `nums[mid]=1`, `nums[hi]=1` → not greater → `hi = 2`, and the range `[1,1,1]` no
longer contains the minimum → **wrong output 1**, right answer **0**. The fix (`hi -= 1` on
ties) is correct but degrades to O(n).

### 7. Interview variations

- **Rotated, with duplicates (LC 154)** — add `elif nums[mid] == nums[hi]: hi -= 1`; O(n) worst
  case, and say so.
- **Search for a target in a rotated array (LC 33)** — decide which half is sorted
  (`nums[lo] <= nums[mid]`), then test whether the target lies inside that sorted half.
- **Find how many times it was rotated** — return `lo`, the index, not the value.
- **Binary search on the answer** ("minimum capacity such that…") — the array is virtual and
  the discard rule is a monotone predicate → **08**.
- **2D: LC 240 Search a 2D Matrix II** — a genuine `a = 3` D&C: compare against `matrix[rm][cm]`
  and eliminate one of the four quadrants (top-left if `v < target`, bottom-right if
  `v > target`), giving `T(n) = 3T(n/2) + O(1) = Θ(n^log₂3) = Θ(n^1.585)` on an n×n matrix —
  **worse** than the O(m + n) staircase walk from the top-right corner. A textbook case of D&C
  being legal, elegant, and the wrong choice. Both verified below, on 300 random row- and
  column-sorted matrices against every target.

```python
def searchMatrix_dc(matrix, target):
    if not matrix or not matrix[0]:
        return False
    def go(r1, c1, r2, c2):
        if r1 > r2 or c1 > c2:
            return False
        if target < matrix[r1][c1] or target > matrix[r2][c2]:
            return False                       # (r1,c1) is the block min, (r2,c2) its max
        rm, cm = (r1 + r2) // 2, (c1 + c2) // 2
        v = matrix[rm][cm]
        if v == target:
            return True
        if v < target:                         # (rm,cm) is the MAX of the top-left block
            return (go(rm + 1, c1, r2, cm) or go(r1, cm + 1, rm, c2)
                    or go(rm + 1, cm + 1, r2, c2))
        else:                                  # (rm,cm) <= every entry of the bottom-right
            return (go(r1, c1, rm, cm) or go(r1, cm + 1, rm, c2)
                    or go(rm + 1, c1, r2, cm))
    return go(0, 0, len(matrix) - 1, len(matrix[0]) - 1)

def searchMatrix_stair(matrix, target):
    r, c = 0, len(matrix[0]) - 1               # start at the top-right corner
    while r < len(matrix) and c >= 0:
        v = matrix[r][c]
        if v == target:
            return True
        if v > target:
            c -= 1                             # whole column c is too big
        else:
            r += 1                             # whole row r is too small
    return False
```

### 8. Practice problems — no solutions

*Entry ticket:* 704 Binary Search · 35 Search Insert Position
*Core:* 153 Find Minimum in Rotated Sorted Array · 33 Search in Rotated Sorted Array · 240 Search a 2D Matrix II · 162 Find Peak Element
*Stretch:* 154 Find Minimum in Rotated Sorted Array II · 4 Median of Two Sorted Arrays

---

## Pattern 4 — Split at the midpoint, handle the crossing case

### 1. Intuition, no code

Some quantities are defined over **contiguous ranges** — a subarray, a substring, a path
through a point. Split the array at the midpoint. Any candidate range is one of exactly three
kinds: entirely left of the split, entirely right of it, or **straddling** it. The first two
are handed to you by recursion. The third is a *restricted* problem: the range must contain
the midpoint, which pins one endpoint of each side — and a pinned endpoint usually turns an
O(n²) search into an O(n) scan.

For maximum subarray: a straddling subarray is *a suffix of the left half plus a prefix of the
right half*, and those two choices are independent, so you maximise each separately in one
backward and one forward scan.

This is the pattern to reach for whenever you can say **"the only hard case is the one that
crosses the middle"**.

### 2. Recognition

Legal when:
- Candidates are **contiguous** ranges (so "left / right / crossing" is exhaustive), and
- the crossing case is **separable** — fixing the split point makes the two sides independent.

Separability is the real condition. For max subarray, `sum(cross) = sum(left part) +
sum(right part)` and each is maximised independently. If the objective coupled the two sides
(e.g. "longest subarray whose max minus min ≤ k"), you cannot maximise them separately and
the combine step is no longer O(n).

**Looks applicable, is not:** *LC 300 Longest Increasing Subsequence.* Subsequences are not
contiguous, so "entirely left / entirely right / crossing" does not partition the candidates —
a crossing subsequence can interleave arbitrarily and the combine step would have to consider
every pair of (left-tail value, right-head value), which is not O(n). → **24**.

### 3. Minimal template, derived from the invariant

**Invariant:** *`go(lo, hi)` returns the answer over all valid ranges **entirely inside**
`[lo, hi]`.*

- Base `lo == hi`: the only non-empty range is `[lo,lo]`, so return `nums[lo]`. It must be
  `nums[lo]` and not `0`, because **the problem requires a non-empty subarray** — encoding
  that in the base case is what makes the all-negative case work.
- `mid = (lo+hi)//2`, recurse on `[lo,mid]` and `[mid+1,hi]` — disjoint and covering.
- Crossing: iterate **outward from the split**. `left_best` = max over suffixes of `[lo,mid]`
  that *end at* `mid`; `right_best` = max over prefixes of `[mid+1,hi]` that *start at*
  `mid+1`. Initialise both to `−inf`, **not 0**: a crossing subarray must take at least one
  element from each side, so the empty suffix/prefix is not a legal choice.
- `max(best_l, best_r, left_best + right_best)` — exhaustive by the three-case partition.

```python
def maxSubArray_dc(nums):
    NEG = float('-inf')
    def go(lo, hi):
        """Best sum over any NON-EMPTY subarray inside nums[lo..hi]."""
        if lo == hi:
            return nums[lo]
        mid = (lo + hi) // 2
        best_l = go(lo, mid)
        best_r = go(mid + 1, hi)
        s, left_best = 0, NEG          # suffixes of the left half; must contain nums[mid]
        for i in range(mid, lo - 1, -1):
            s += nums[i]
            left_best = max(left_best, s)
        s, right_best = 0, NEG         # prefixes of the right half; must contain nums[mid+1]
        for i in range(mid + 1, hi + 1):
            s += nums[i]
            right_best = max(right_best, s)
        return max(best_l, best_r, left_best + right_best)
    return go(0, len(nums) - 1)
```

### 4. Worked example — LC 53 Maximum Subarray (Medium)

**a. Statement.** Find the contiguous **non-empty** subarray with the largest sum; return the
sum. Constraints: `1 ≤ n ≤ 10⁵`, `−10⁴ ≤ nums[i] ≤ 10⁴`. Follow-up: *"solve it using the
divide and conquer approach, which is more subtle."*

Two constraints matter: **non-empty** (so an all-negative array answers with its largest
element, not 0) and **negative values allowed** (so you cannot assume prefix sums increase).

**Thought process — what actually goes through your head, in order:**

1. *Contiguous, **non-empty**, negatives allowed, `n ≤ 10⁵`, and the follow-up asks for divide
   and conquer by name.* The two constraints only bite in combination: because the subarray
   must be non-empty **and** values can be negative, an all-negative array has to answer with
   its largest element rather than 0. I write that down as a test case before I write any
   code, because it is the one every wrong version fails.
2. *First idea: prefix sums — `max over j of (pre[j] − min prefix before j)`.* It works, and
   it is O(n). I reject it for this question anyway: it is inherently a left-to-right sweep,
   so it teaches me nothing about how to split, and the follow-up asked for D&C. *Second, more
   expensive wrong turn:* `dp[i][j]` = best sum inside `[i, j]`. It feels like progress
   because it is a recurrence, but it is O(n²) time **and** O(n²) space — at n = 10⁵ that is
   10¹⁰ cells and does not even fit in memory, and it is strictly worse than both real
   answers. Lesson: having a table is not the same as having a recursion.
3. *Second idea: split at the midpoint and ask what a subarray can be.* It lies entirely in
   the left half, entirely in the right half, or it **contains the midpoint**. The first two
   are exactly what the recursive calls return. For the third, the sum decomposes as
   `sum(i..mid) + sum(mid+1..j)`, and `i` and `j` range over their halves **independently** —
   so I maximise a suffix and a prefix separately, in two linear scans instead of a quadratic
   search over pairs. That independence is the entire reason the combine is O(n).
4. *The pattern fires* on the cue "the only hard case is the one that crosses the middle",
   which is available for any contiguous-range objective that separates at the split point.
   Two mistakes I now avoid deliberately. I must scan **outward from `mid`**: a forward scan
   from `lo` computes prefixes of the left half, which need not touch `mid`, and on
   `[3,−2,5,−1]` that glues `[3]` to `[5]` and reports **8** instead of 6. And I seed both
   scans at `−inf`, not 0 — a crossing subarray must take at least one element from each side,
   and seeding at 0 admits the empty part and returns 0 on `[−3,−1,−2]`.

**b. Brute force.** All `n(n+1)/2` subarrays, each summed: O(n³) naively, O(n²) with a running
sum. At n = 10⁵, both are out.

**c. The key observation.** The best subarray either avoids the midpoint or contains it. If it
contains it, it decomposes uniquely into a suffix of the left half and a prefix of the right
half, and those halves' sums add — so maximise them **independently**, in linear time.

**d. Derivation.** Three exhaustive cases → `max` of three numbers. Cases 1–2 are recursive
calls. Case 3 is two linear scans outward from `mid`. Recurrence `T(n) = 2T(n/2) + O(n)`.

**e. Dry run** on `nums = [3, -2, 5, -1]` (answer 6, from `[3,-2,5]`):

| call | mid | left ans | right ans | left-suffix sums (from mid down) | right-prefix sums (from mid+1 up) | cross | returns |
|---|---|---|---|---|---|---|---|
| `go(0,0)` | — | — | — | — | — | — | **3** |
| `go(1,1)` | — | — | — | — | — | — | **−2** |
| `go(0,1)` | 0 | 3 | −2 | `i=0: 3` → best 3 | `i=1: −2` → best −2 | 1 | **3** |
| `go(2,2)` | — | — | — | — | — | — | **5** |
| `go(3,3)` | — | — | — | — | — | — | **−1** |
| `go(2,3)` | 2 | 5 | −1 | `i=2: 5` → best 5 | `i=3: −1` → best −1 | 4 | **5** |
| `go(0,3)` | 1 | 3 | 5 | `i=1: −2`, `i=0: 1` → best **1** | `i=2: 5`, `i=3: 4` → best **5** | **6** | **6** |

Note the last row: the winning subarray `[3,−2,5]` is found *only* in the crossing case, and
only because the left scan was willing to accept the intermediate `−2` to reach the `3`.

**f. Final code** — the template above, plus Kadane for contrast (both verified against an
O(n²) brute force on 800 random arrays, all-negative arrays included):

```python
def maxSubArray_kadane(nums):
    best = cur = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)          # extend the run ending here, or restart at x
        best = max(best, cur)
    return best
```

**g. Complexity.**

- **D&C:** time **O(n log n)** — `T(n) = 2T(n/2) + Θ(n)`, master case 2, because the two
  crossing scans together touch every index of `[lo,hi]` exactly once. Space **O(log n)** —
  recursion depth only; the scans are in place.
- **Kadane:** time **O(n)** — one pass, O(1) work per element. Space **O(1)**.

**So why ever write the D&C version?** Three reasons, and they are the actual interview
content: (i) it generalises to a **segment tree** — store (total, best-prefix, best-suffix,
best-subarray) per node and you can answer max-subarray on *any range* in O(log n) and support
updates (the classic "GSS1" problem in competitive programming); Kadane cannot do range queries.
(ii) It parallelises; Kadane is inherently sequential. (iii) It survives objective changes that
break Kadane's "extend or restart" argument.

### 5. Correctness / invariant proof

*Claim:* `go(lo, hi)` returns `max { sum(nums[i..j]) : lo ≤ i ≤ j ≤ hi }`.

*Base:* `lo == hi` — the only candidate is `[lo,lo]`, value `nums[lo]`. ✓

*Step:* let `S = {(i,j) : lo ≤ i ≤ j ≤ hi}`. Partition `S` by the position of `mid`:
- `j ≤ mid` → the range lies in `[lo, mid]`; max over these is `go(lo, mid)` by induction.
- `i ≥ mid+1` → lies in `[mid+1, hi]`; max is `go(mid+1, hi)` by induction.
- `i ≤ mid < j` → the range **contains both `mid` and `mid+1`**.

These three classes are disjoint (a range with `j ≤ mid` cannot have `j > mid`) and exhaustive
(given `i ≤ j`, either `j ≤ mid`, or `i > mid`, or `i ≤ mid < j`). For the third class,
`sum(nums[i..j]) = sum(nums[i..mid]) + sum(nums[mid+1..j])`, and `i` ranges freely over
`[lo, mid]` while `j` ranges freely over `[mid+1, hi]` — **independently**. Therefore the max
over the class equals `(max over i of the suffix sum) + (max over j of the prefix sum)`, which
is precisely `left_best + right_best`. The scans compute those maxima by accumulating outward,
each partial sum being exactly one candidate. Taking the max of the three class-maxima gives
the max over `S`. ∎

*Why `−inf` and not 0:* the third class requires `i ≤ mid` and `j ≥ mid+1`, i.e. both parts
non-empty. Seeding at 0 admits the empty part, which is not in the class.

### 6. Common mistakes, with concrete counterexamples

**M1 — Seeding the crossing scans at 0.** Input `[-3, -1, -2]` → **wrong output 0**, right
answer **−1**. (Verified.) The empty subarray is not allowed.

**M2 — Same bug in Kadane:** `best = cur = 0`. Input `[-3, -1, -2]` → **wrong output 0**,
right answer **−1**. (Verified.) Seed with `nums[0]`, not 0.

**M3 — `go(lo, mid)` and `go(mid, hi)`.** Overlapping halves: `go(mid, hi)` with `lo == mid`
does not shrink → `RecursionError`. Input `[1, 2]`: `mid = 0`, and `go(0, 1)` calls `go(0, 1)`.

**M4 — Scanning the crossing case from `lo` upward instead of from `mid` downward.** The
suffix must *end at `mid`*; accumulating forward from `lo` computes prefix sums of the left
half, which do not have to include `mid`. On `[3, -2, 5, -1]` at the top-level call it would
report left-best `3` (the prefix `[3]`) and cross `3 + 5 = 8` — **wrong output 8**, right
answer **6**, because `[3]` and `[5]` are not contiguous.

**M5 — Claiming D&C is optimal.** It is O(n log n); Kadane is O(n). If the interviewer asked
for D&C, give it, then say "Kadane does this in one pass, and here is why the D&C version is
still the one you want if you need range queries."

### 7. Interview variations

- **Return the indices, not just the sum.** Carry `(best, i, j)` triples through the recursion
  and through the two scans; the crossing case's indices are the argmax of each scan.
  (Verified on 400 random arrays.)
- **Maximum product subarray (LC 152).** Kadane's "extend or restart" needs *two* running
  values (max and min, because a negative flips them). The D&C version needs best-suffix and
  worst-suffix per side too.
- **Circular array (LC 918).** Answer = `max(normal Kadane, total − min-subarray)`, with the
  all-negative case handled separately.
- **Maximum submatrix sum.** Fix a pair of rows, collapse to 1D, run Kadane: O(n²m).
- **Range queries / updates** → segment tree storing (sum, prefix, suffix, best) → **28**.
- **At most k elements / at least k elements** — the crossing case now has a length coupling,
  so the two sides are no longer independent; this is where the pattern stops being cheap.

### 8. Practice problems — no solutions

*Entry ticket:* 53 Maximum Subarray · 121 Best Time to Buy and Sell Stock
*Core:* 152 Maximum Product Subarray · 918 Maximum Sum Circular Subarray · 1749 Maximum Absolute Sum of Any Subarray
*Stretch:* 2100 Find Good Days to Rob the Bank · 2407 Longest Increasing Subsequence II · 2569 Handling Sum Queries After Update

---

## Pattern 5 — Split at every operator: divide-and-conquer over structure

### 1. Intuition, no code

Sometimes the split point is not the midpoint — it is **every possible position**, and you
take the union of the results. This is the shape of "enumerate all ways to parenthesise /
partition / build".

For an arithmetic expression, a full parenthesisation is determined by choosing **which
operator is applied last**. Choose one; everything to its left is a self-contained expression,
everything to its right likewise, and they are independent. So the set of values of the whole
is the set of `l op r` over all `l` produced by the left part and all `r` by the right part —
and each part is the same problem on a shorter string.

The picture is a binary tree over the operand list: you are enumerating all binary trees whose
leaves are the operands in order. There are Catalan(#operators) of them — verified: 1, 1, 2, 5,
14, 42, 132, 429 for 0..7 operators.

### 2. Recognition

Legal when:
- The object has a **last operation** / **root** that splits it into two independent
  sub-objects, and
- the answer for the whole is a function of the answers for the parts, applied over all
  choices of split.

Signals: "all possible results", "different ways to", "add parentheses", "all valid BSTs",
"burst balloons", "minimum cost to merge".

**Looks applicable, is not:** *LC 227 Basic Calculator II.* It asks for **the** value under
standard precedence — a single parse, not an enumeration. Use a stack → **11**. The giveaway
is "the result" (singular) versus "all possible results".

**The overlap trap.** This family *does* usually have overlapping subproblems: `"3-4"` appears
inside several different splits of a longer expression. Whether to memoise depends on whether
the answer per subproblem is small. Measured on `2-2-2-2-2-2-2-2-2-2` (10 operands): plain
recursion executes **41,990** function bodies; memoised, **10** distinct substrings (all
same-length substrings are literally equal here). On a generic expression with distinct
operands, memoised executes **54** — one per `(i,j)` operand range. Both return **4,862**
values = Catalan(9). The **output** stays exponential; only the recomputation goes away.

### 3. Minimal template, derived from the invariant

**Invariant:** *`go(s)` returns the list of every value `s` can take under some full
parenthesisation.*

- Base `s.isdigit()`: a string with no operator is a single number, so the only value is
  `int(s)`. `isdigit` (not `len(s)==1`) because operands can be multi-digit ("11").
- Loop over positions: `ch` at index `i` being an operator means *"apply this one last"*. The
  left sub-expression is `s[:i]`, the right is `s[i+1:]` — both strictly shorter, so the
  recursion terminates.
- Nested loops over `go(s[:i])` × `go(s[i+1:])`: the choices are independent, so the Cartesian
  product is exactly the set of results for this split.
- `res.append(...)` rather than a set: LC 241 counts duplicates as separate results
  (`"2*3-4*5"` returns `−10` twice), so **do not deduplicate**.

```python
def diffWaysToCompute(expression):
    def go(s):
        if s.isdigit():                       # no operator left: the value is s itself
            return [int(s)]
        res = []
        for i, ch in enumerate(s):
            if ch in '+-*':                   # split HERE = apply this operator last
                for l in go(s[:i]):
                    for r in go(s[i + 1:]):
                        res.append(l + r if ch == '+' else
                                   l - r if ch == '-' else l * r)
        return res
    return go(expression)
```

### 4. Worked example — LC 241 Different Ways to Add Parentheses (Medium)

**a. Statement.** Given an expression of non-negative integers and the operators `+ - *`,
return **all** possible results from grouping numbers and operators in every valid way, in any
order. Constraints: `1 ≤ len(expression) ≤ 20`, all integer operands in `[0, 99]`, and the
number of results is guaranteed `≤ 10⁴`.

`len ≤ 20` allows at most ~10 operands, so Catalan(9) = 4,862 ≤ 10⁴ — the constraints are
sized precisely so the exponential enumeration is acceptable. That is the constraint telling
you the intended solution is exponential.

**Thought process — what actually goes through your head, in order:**

1. *"Return **all** possible results."* The plural is the entire problem. It tells me
   precedence is irrelevant — I am not evaluating an expression, I am enumerating groupings —
   and that the output itself may be large. I check the size: `len ≤ 20` allows at most ~10
   operands, and the statement promises at most 10⁴ results; Catalan(9) = 4,862 slides in
   just under that. The constraints are sized precisely so that an exponential enumeration is
   the *intended* answer, which is permission, not a warning.
2. *First idea: build every parenthesised string and `eval` it.* Rejected twice over — it
   costs the same exponential count **plus** a string build and a parse per candidate, and
   `eval` on problem input is something I should not put in front of an interviewer. *Second
   wrong turn, and the one I actually make:* the input looks like an expression, so I reach
   for the two-stack / shunting-yard calculator I already know. Then I re-read the statement.
   That machinery computes **the** value under standard precedence — `−14` for `"2*3-4*5"` —
   which is exactly *one* of the five answers. The giveaway was "all possible results"
   (plural) versus "the result" (singular).
3. *Second idea: characterise a parenthesisation instead of building one.* Every full
   parenthesisation applies exactly one operator **last**. Fix that operator: everything to
   its left is a self-contained expression, everything to its right likewise, and the two are
   completely independent. So the values of the whole are `l ⊕ r` over the **Cartesian
   product** of the two sides' value lists — and each side is the same problem on a strictly
   shorter string. The picture is a binary tree over the operand list, which is why the count
   is Catalan.
4. *The pattern fires:* cue is "all possible ways to …" over a sequence with a split point,
   so the split is not the midpoint — it is **every operator position**, unioned. Two traps I
   disarm before typing. The base case must be `s.isdigit()` and not `len(s) == 1`: on `"11"`
   the latter finds no operator, returns `[]`, and empties every product above it. And I must
   **not** deduplicate — `"2*3-4*5"` legitimately produces `−10` twice, from `2·((3−4)·5)` and
   `((2·3)−4)·5`, and LC 241 compares multisets.

**b. Brute force.** Generate every string with every parenthesisation and `eval` it. Same
exponential count, plus string building and a parse per candidate — and `eval` on input is
a security smell you should not offer in an interview.

**c. The key observation.** A parenthesisation is uniquely identified by its **root operator**
(the one applied last). Choosing the root splits the expression into two independent
sub-expressions.

**d. Derivation.** `values(s) = ⋃_{i : s[i] is an operator} { l ⊕ᵢ r : l ∈ values(s[:i]),
r ∈ values(s[i+1:]) }`. Base case: no operator → one value. Direct transcription gives the code.

**e. Dry run** on `"2*3-4*5"` (expected `[-34, -10, -14, -10, 10]` in some order):

| split at | left | right | `values(left)` | `values(right)` | contributes |
|---|---|---|---|---|---|
| `i=1` (`*`) | `"2"` | `"3-4*5"` | `[2]` | `[-17, -5]` | `2·(−17) = −34`, `2·(−5) = −10` |
| `i=3` (`-`) | `"2*3"` | `"4*5"` | `[6]` | `[20]` | `6 − 20 = −14` |
| `i=5` (`*`) | `"2*3-4"` | `"5"` | `[-2, 2]` | `[5]` | `(−2)·5 = −10`, `2·5 = 10` |

with the sub-results themselves derived the same way:

| sub-call | splits | result |
|---|---|---|
| `"3-4*5"` | `i=1`: `3 − (4·5) = −17` · `i=3`: `(3−4)·5 = −5` | `[-17, -5]` |
| `"2*3-4"` | `i=1`: `2·(3−4) = −2` · `i=3`: `(2·3)−4 = 2` | `[-2, 2]` |
| `"2*3"`, `"4*5"`, `"3-4"` | single operator | `[6]`, `[20]`, `[-1]` |

Final: `[-34, -10, -14, -10, 10]`. **Two `−10`s** — `2·((3−4)·5)` and `((2·3)−4)·5` — and both
must be reported.

**f. Final code** — the template above (verified against an independent enumeration over
binary trees of the operand list on 60 random expressions, and `|result| == Catalan(#ops)` for
0..7 operators), plus the memoised variant:

```python
def diffWaysToCompute_memo(expression):
    @lru_cache(maxsize=None)
    def go(s):
        if s.isdigit():
            return (int(s),)
        res = []
        for i, ch in enumerate(s):
            if ch in '+-*':
                for l in go(s[:i]):
                    for r in go(s[i + 1:]):
                        res.append(l + r if ch == '+' else
                                   l - r if ch == '-' else l * r)
        return tuple(res)
    return list(go(expression))
```

`lru_cache` requires hashable arguments and return values, hence tuples rather than lists.

**g. Complexity.** Let `m` be the number of operators. The number of results is the Catalan
number `C(m) = binom(2m, m)/(m+1) = Θ(4^m / m^1.5)`, and every result is produced by exactly
one combination, so **any** correct algorithm is Ω(C(m)) — the output alone is exponential.
Plain recursion: **O(4^m / m^1.5 · m)** roughly, since each of the C(m) results is built by a
constant amount of work but is re-derived through repeated subproblems. Memoised: **O(m²)
subproblems** (one per operand range `(i,j)`), each combining lists whose total size is
bounded by the Catalan numbers → still exponential in output, but no recomputation. Space:
plain **O(m)** stack + O(output); memoised adds **O(m² · output)** for the cache.

### 5. Correctness / invariant proof

*Claim:* `go(s)` returns exactly the multiset of values of `s` over all full parenthesisations.

*Base:* `s` has no operator ⇒ exactly one parenthesisation (the number itself) ⇒ `[int(s)]`. ✓

*Step:* every full parenthesisation of `s` has a unique **outermost** operation; let it be the
operator at index `i`. Then the parenthesisation restricted to `s[:i]` is a full
parenthesisation of `s[:i]`, likewise for `s[i+1:]`, and the value is `l ⊕ r`. Conversely,
every pair (parenthesisation of `s[:i]`, parenthesisation of `s[i+1:]`) yields a distinct full
parenthesisation of `s` rooted at `i`. So the map is a **bijection** between
`{parenthesisations of s rooted at i}` and `values(s[:i]) × values(s[i+1:])`. Different `i`
give different roots, hence disjoint classes, so the union over `i` is exact and no
parenthesisation is counted twice or missed. By induction the recursive calls enumerate their
classes exactly. ∎

The bijection is why the count is Catalan: it is exactly the recurrence
`C(m) = Σ_{i=0}^{m-1} C(i)·C(m-1-i)`.

### 6. Common mistakes, with concrete counterexamples

**M1 — Deduplicating the results.** Using a `set`. `"2*3-4*5"` → **wrong output 4 values**
(`{−34, −14, −10, 10}`), right answer **5 values** including `−10` twice. LC 241 compares
multisets.

**M2 — `len(s) == 1` as the base case.** Input `"11"` → the loop finds no operator, returns
`[]`, and the parent's Cartesian product is empty → **wrong output `[]`**, right answer
`[11]`. Use `s.isdigit()`.

**M3 — Splitting at digits too.** `if ch in '+-*'` guards the split; without it, `s[:i]` can
be `"1"` and `s[i+1:]` `""` for a multi-digit operand, producing garbage or a crash.

**M4 — Assuming precedence.** `"2*3-4*5"` under normal precedence is `−14`, which is only
**one** of the five answers. The problem asks for all groupings, not the standard value.

**M5 — Memoising on the wrong key.** Caching on `(i, j)` index pairs while the recursion
passes *strings* means two different ranges with equal text share a cache entry — which is
actually fine (equal text ⇒ equal value multiset), but the reverse (caching on a string when
context matters) is not. Here the substring **is** the complete state, which is exactly why
`lru_cache` on `s` is sound.

### 7. Interview variations

- **Count the ways only** — you do not need the values, just Catalan numbers; O(m) with DP.
- **LC 95 Unique Binary Search Trees II** — identical shape: choose the root value, recurse on
  the value ranges left and right, take the Cartesian product of subtree lists.
- **LC 96 Unique Binary Search Trees** — the counting version, Catalan again.
- **LC 312 Burst Balloons** — same "choose the last one" trick, but the split is over the
  *last balloon burst*, and it **must** be memoised: the subproblems overlap heavily and the
  answer per subproblem is a single number, so `O(n³)` DP → **24**.
- **LC 1039 Minimum Score Triangulation** / **LC 1000 Minimum Cost to Merge Stones** — interval
  DP, same recursion, memoised.
- **Return the expression strings, not the values** — carry strings alongside, or rebuild.
- **Include division** — add a guard for divide-by-zero and decide on integer vs float.

### 8. Practice problems — no solutions

*Entry ticket:* 96 Unique Binary Search Trees · 241 Different Ways to Add Parentheses
*Core:* 95 Unique Binary Search Trees II · 894 All Possible Full Binary Trees · 1130 Minimum Cost Tree From Leaf Values
*Stretch:* 312 Burst Balloons · 1039 Minimum Score Triangulation of Polygon · 1000 Minimum Cost to Merge Stones

---

## Pattern 6 — Tournament: pairwise reduction

### 1. Intuition, no code

You have `k` things to combine and a binary combine operation. The naive approach folds them
one at a time into an accumulator: `((a₁ ⊕ a₂) ⊕ a₃) ⊕ … ⊕ a_k`. If the cost of `⊕` grows with
the size of its arguments, the accumulator gets re-scanned every time — that is the
`1 + 2 + 3 + … + k` shape, quadratic in `k`.

Pair them up instead, like a knockout tournament: combine `k/2` disjoint pairs, then `k/4`
pairs of results, and so on. Now **every element is touched exactly once per round**, and
there are `⌈log₂k⌉` rounds. Total cost `N·log k` where `N` is the total size.

The difference is entirely about *who gets re-scanned*. In the fold, the accumulator (which
grows to size `N`) is re-scanned `k` times. In the tournament, no element is ever in a "big"
argument more than `log k` times.

### 2. Recognition

Legal when the combine operation is **associative** (so you may re-bracket freely). Signals:
"merge k sorted …", "combine k …", "the union of k …". Ask: *does the cost of one combine
depend on the size of its inputs?* If yes, folding is quadratic and the tournament wins.

**Looks applicable, is not:** *"apply k transformations to an array in order"* where the
operations are **not associative** (e.g. "reverse the first i, then add 1, then reverse"). You
cannot re-bracket, so no tournament. Also not applicable when the combine is O(1) regardless
of size (then folding is already O(k)).

### 3. Minimal template, derived from the invariant

**Invariant:** *`go(lo, hi)` returns the combination of `lists[lo..hi]`, and touches each of
their elements exactly once per level of the recursion.*

- `lo == hi` → nothing to combine, return the single item.
- `mid = (lo+hi)//2` splits the *index range of lists*, not the data — the halves hold
  disjoint sets of lists, so the total data at each level is `N`.
- The combine is `mergeTwo`, which is O(size of its two arguments) because each node is linked
  exactly once and never revisited.
- Depth is `⌈log₂k⌉` because the index range halves; total `O(N log k)`.

```python
def mergeTwo(a, b):
    dummy = ListNode()
    tail = dummy
    while a and b:
        if a.val <= b.val:
            tail.next = a; a = a.next
        else:
            tail.next = b; b = b.next
        tail = tail.next
    tail.next = a if a else b          # one list is exhausted; splice the rest
    return dummy.next

def mergeKLists(lists):
    if not lists:
        return None
    def go(lo, hi):
        if lo == hi:
            return lists[lo]
        mid = (lo + hi) // 2
        return mergeTwo(go(lo, mid), go(mid + 1, hi))
    return go(0, len(lists) - 1)
```

### 4. Worked example — LC 23 Merge k Sorted Lists (Hard)

**a. Statement.** Merge `k` sorted linked lists into one sorted linked list. Constraints:
`0 ≤ k ≤ 10⁴`, each list length `0..500`, and **the sum of all list lengths `N ≤ 10⁴`**. Note
`k` can be **0** and individual lists can be **empty** (`null`) — both are real test cases, and
`k` can exceed `N`, which is exactly the regime where `O(k·N)` folding dies.

**Thought process — what actually goes through your head, in order:**

1. *`k ≤ 10⁴` lists, but the **total** number of nodes `N ≤ 10⁴`.* That asymmetry is the
   whole problem: `k` can exceed `N`, so most lists are empty or a single node. It means any
   cost shaped like O(k·N) is 10⁸ while O(N log k) is ~1.3·10⁵ — the difference between TLE
   and instant. I also note the degenerate inputs the constraints permit: `k = 0`, and `null`
   sublists inside a non-empty list of lists. Those are real test cases, not edge-case
   paranoia.
2. *First idea: dump every value into a list, sort, rebuild.* O(N log N), O(N) space,
   correct — I will say it out loud as a baseline and then reject it, because it throws away
   the single fact I was given, that the inputs are **already sorted**. *Second wrong turn,
   and the seductive one:* fold the lists into an accumulator, `acc = mergeTwo(acc, lists[i])`.
   It looks cheap — only k merges, and each merge is linear! — but the accumulator grows
   toward N and gets **re-scanned on every one of them**, so it is O(k·N). Measured with
   k = 64 lists of 50 nodes: **104,000** node visits versus 19,200. At k = 10⁴ it is a
   guaranteed TLE, and the failure is invisible in the code's shape.
3. *Second idea: pair the lists off like a knockout tournament.* The realisation is that the
   problem was never "make merge faster" — it was **who gets re-scanned**. If I merge
   disjoint pairs, then pairs of results, and so on, the merges at any one round operate on
   disjoint data, so a round moves each node exactly once, and there are `⌈log₂k⌉` rounds.
   O(N log k), and no node is ever inside a "big" argument more than log k times.
4. *The pattern fires:* cue is "merge k …" where the cost of one combine **grows with its
   arguments' size** — plus the combine is associative, so I am allowed to re-bracket at all.
   Two honesty checks before I finish. The min-heap alternative is the **same** O(N log k), so
   I must not claim D&C is asymptotically better; the real differentiators are space (O(1)
   iterative versus O(k)), streaming, and cache behaviour. And if I write the heap, the tuple
   needs an index tie-breaker — `ListNode` has no `__lt__`, so the first tie on `val` makes
   `heapq` compare nodes and raise `TypeError`.

**b. Brute force.** Collect all `N` values into a list, sort, rebuild: O(N log N) time, O(N)
extra space. Completely acceptable and worth stating — but it throws away the fact that the
inputs are already sorted, and it uses O(N) space.

**c. The key observation.** Merging two sorted lists is O(their combined length). Folding
one-at-a-time makes the accumulator grow to `N` and re-scans it `k` times → O(k·N). Pairing
means each node participates in exactly `log₂k` merges → O(N log k).

**d. Derivation.** Split the *array of lists* in half, merge each half recursively, merge the
two results. `T(k) = 2T(k/2) + O(N)` where the O(N) is the top-level merge — but the work per
*level* is O(N) total (the merges at one level are on disjoint data), and there are `log₂k`
levels, so O(N log k).

**e. Dry run** with `k = 5` lists `A B C D E` (bottom-up form; the recursion produces the same
tree):

| round | step | merges performed | live lists |
|---|---|---|---|
| 0 | — | — | `A B C D E` |
| 1 | step=1 | `A⊕B`, `C⊕D` | `AB _ CD _ E` |
| 2 | step=2 | `AB⊕CD` | `ABCD _ _ _ E` |
| 3 | step=4 | `ABCD⊕E` | `ABCDE` |

`⌈log₂5⌉ = 3` rounds; each round moves every live node at most once.

**f. Final code.** The recursive version above, its iterative twin, and the heap alternative —
all three verified to agree on 600 random cases (including `k = 0` and empty sublists):

```python
def mergeKLists_iter(lists):
    if not lists:
        return None
    lists = list(lists)
    n = len(lists)
    step = 1
    while step < n:                    # round r merges lists 2^r apart
        for i in range(0, n - step, 2 * step):
            lists[i] = mergeTwo(lists[i], lists[i + step])
        step *= 2
    return lists[0]

def mergeKLists_heap(lists):
    h = [(node.val, i, node) for i, node in enumerate(lists) if node]
    heapq.heapify(h)                   # O(k)
    dummy = ListNode(); tail = dummy
    while h:
        _, i, node = heapq.heappop(h)  # O(log k)
        tail.next = node; tail = node
        if node.next:
            heapq.heappush(h, (node.next.val, i, node.next))
    tail.next = None
    return dummy.next
```

**g. Complexity — and the honest comparison.**

| Approach | Time | Reason | Space |
|---|---|---|---|
| Naive fold | **O(k·N)** | the accumulator grows to N and is re-scanned k times | O(1) |
| **Pairwise D&C** | **O(N log k)** | log₂k rounds, each touching every node once | O(log k) stack (O(1) iterative) |
| Min-heap | **O(N log k)** | one push + one pop per node, heap size ≤ k | **O(k)** for the heap |
| Collect + sort | O(N log N) | Timsort over all values | O(N) |

The D&C and the heap have the **same** asymptotic time. The differences: D&C uses O(1) extra
space in its iterative form versus O(k) for the heap; the heap is *online* (it can consume
streams whose lengths are unknown) while D&C needs all `k` lists up front; the heap's `log k`
is paid per node as a real `heappush`/`heappop`, while D&C's is paid as sequential pointer
walks, which is far more cache-friendly. Measured with k = 64 lists of 50 nodes (N = 3200):
D&C performs **19,200** node visits — exactly `N · log₂64 = 3200 × 6` — while the naive fold
performs **104,000**, close to `k·N/2 = 102,400`.

The tuple `(node.val, i, node)` in the heap version is not decoration: `ListNode` has no
`__lt__`, so a tie on `val` would make `heapq` compare the nodes and raise `TypeError`. The
index `i` is a unique tie-breaker that is always comparable.

### 5. Correctness / invariant proof

*`mergeTwo` is correct:* invariant — *the nodes already linked after `dummy` are sorted, and
every one of them is ≤ every node remaining in `a` or `b`.* Initially vacuous. Each iteration
appends `min(a.val, b.val)`; since `a` and `b` are individually sorted, that value is ≤ all
remaining nodes in both, so the invariant is restored. On exit one list is empty and the other
is sorted with all values ≥ everything emitted, so splicing it preserves order. Using `<=`
rather than `<` keeps equal elements in the order (a before b), making the merge **stable**. ∎

*`mergeKLists` is correct:* induction on `hi − lo`. Base `lo == hi` returns a sorted list by
hypothesis. Step: both recursive calls return sorted lists containing exactly the nodes of
their index ranges (disjoint, covering), and `mergeTwo` returns a sorted list of their union. ∎

*The cost bound:* at recursion depth `d` there are ≤ `2^d` calls whose index ranges are
disjoint, so the total number of nodes involved across one depth is ≤ `N`; each is moved once
by the merge at that depth. Depth ≤ `⌈log₂k⌉`. Hence O(N log k). ∎

### 6. Common mistakes, with concrete counterexamples

**M1 — Folding instead of pairing.** `acc = mergeTwo(acc, lst)` in a loop. Correct, but with
k = 64 lists of 50 nodes it performs **104,000** node visits versus **19,200** — and at
k = 10⁴ it is a guaranteed TLE. Concretely: with k = 10⁴ lists of 1 node, the fold does
~5·10⁷ operations, the tournament ~1.3·10⁵.

**M2 — Not handling `k == 0` or `null` sublists.** `mergeKLists([])` must return `None`.
Without the `if not lists` guard the call is `go(0, -1)`: `lo != hi`, and
`mid = (0 + (−1)) // 2 = −1` (Python floors toward −∞), so it calls `go(0, −1)` again —
**`RecursionError`**, not an index error, which makes it slower to diagnose. (Verified.) And
`lists = [None, None]` must return `None`, which `mergeTwo(None, None)` does handle — check it.

**M3 — Heap without a tie-breaker.** `heapq.heappush(h, (node.val, node))` on
`[[1,2],[1,3]]` raises `TypeError: '<' not supported between instances of 'ListNode' and
'ListNode'` the moment two values tie. Right output `[1,1,2,3]`; actual output: an exception.

**M4 — Forgetting `tail.next = None` in the heap version.** The last node emitted may still
point into its original list, producing a list with extra trailing nodes (or a cycle, if the
lists shared nodes).

**M5 — Claiming the heap is asymptotically better than D&C.** Both are O(N log k). Say the
right differentiator (space, streaming, cache behaviour), not a false complexity claim.

### 7. Interview variations

- **Merge k sorted *arrays*** — same tournament, or a heap; if the arrays are wildly uneven in
  length, merging the two *shortest* first (a Huffman-style priority queue on length) beats
  index-pairing.
- **k-way merge of streams too large for memory** — the heap version, because it is online.
- **LC 21 Merge Two Sorted Lists** — the base operation alone.
- **LC 88 Merge Sorted Array** — in place, so merge **from the back** to avoid overwriting.
- **Merge k sorted lists into an array of the k-th smallest per position**, or
  **LC 632 Smallest Range Covering Elements from K Lists** — the heap generalises, the
  tournament does not.
- **Concatenate k strings** — the same fold-versus-pair issue; in Python `''.join(parts)` is
  the built-in tournament.

### 8. Practice problems — no solutions

*Entry ticket:* 21 Merge Two Sorted Lists · 88 Merge Sorted Array
*Core:* 23 Merge k Sorted Lists · 148 Sort List · 632 Smallest Range Covering Elements from K Lists
*Stretch:* 378 Kth Smallest Element in a Sorted Matrix · 1439 Find the Kth Smallest Sum of a Matrix With Sorted Rows

---

## Pattern 7 — Halve the exponent

### 1. Intuition, no code

`x^n = (x^(n/2))^2` for even `n`, and `x · (x^((n-1)/2))^2` for odd `n`. Each step **halves**
the exponent at the cost of one multiplication, so you reach `n = 0` in `log₂n` steps instead
of `n`.

The same identity works for anything with an associative product: matrices (giving O(log n)
Fibonacci), modular arithmetic (the basis of RSA), permutations, and "apply this transition
`n` times" problems. The operation being **associative** is the only requirement —
commutativity is not needed.

The iterative form is the binary expansion read directly: `x^13 = x^8 · x^4 · x^1` because
13 = 1101₂. You square `x` each round and multiply it into the result whenever the current
bit is 1.

### 2. Recognition

Signals: an exponent up to 10⁹ or 2³¹; "compute `a^b mod m`"; "the state after n steps" where
one step is a fixed linear map; "n-th Fibonacci with n up to 10¹⁸".

**Looks applicable, is not:** *"apply the operation n times"* where the operation is **not
associative** or **depends on the step index** (e.g. "on step `i`, add `i`"). Squaring requires
that `f^(2k) = (f^k)^2`, which fails the moment a step depends on which step it is.

### 3. Minimal template, derived from the invariant

**Recursive form. Invariant:** *`myPow_rec(x, n)` returns `x**n` exactly.*

- `n < 0` → `x^n = 1/x^(−n)`; do this once at the top, not inside the loop.
- `n == 0` → `1.0` (the identity of multiplication) — this is the base case, and it must be
  `1.0` not `x`, or every result is off by a factor of `x`.
- **Compute `half` once and reuse it.** `myPow(x, n//2) * myPow(x, n//2)` calls the same
  subproblem twice: `T(n) = 2T(n/2) + O(1)` = O(n) calls instead of O(log n). Measured: for
  `n = 2²⁰` the two-call version executes **4,194,303** bodies; the one-call version, 21.
- Odd `n`: `n // 2` floors, losing one factor of `x`, so multiply it back.

**Iterative form. Invariant:** *`result · x^n = x₀^n₀`* (the answer, factored into what we have
already accumulated and what is left to do). Each round consumes one bit of `n`: if the bit is
1 we move a factor of `x` from the "left to do" side into `result`; then `x` squares and `n`
halves, preserving the invariant. When `n` hits 0 the invariant reads `result = x₀^n₀`.

```python
def myPow_rec(x, n):
    if n < 0:
        return 1 / myPow_rec(x, -n)
    if n == 0:
        return 1.0
    half = myPow_rec(x, n // 2)                 # ONE call, reused twice
    return half * half if n % 2 == 0 else half * half * x

def myPow(x, n):
    if n < 0:
        x, n = 1 / x, -n
    result = 1.0
    while n:                                    # n's binary digits, low to high
        if n & 1:
            result *= x
        x *= x                                  # x is now x^(2^bit_index)
        n >>= 1
    return result
```

### 4. Worked example — LC 50 Pow(x, n) (Medium)

**a. Statement.** Implement `pow(x, n)`. Constraints: `−100.0 < x < 100.0`,
`−2³¹ ≤ n ≤ 2³¹ − 1`, and either `n` is non-zero or `x` is non-zero;
`|x^n| ≤ 10⁴` is guaranteed for the answer.

`n = −2³¹` is the trap: in a language with 32-bit ints, `-n` overflows. Python's integers are
unbounded so `-(-2**31)` is fine — say this out loud rather than silently benefiting from it.

**Thought process — what actually goes through your head, in order:**

1. *The exponent range is the entire signal.* `−2³¹ ≤ n ≤ 2³¹−1` means a loop of `|n|`
   multiplications is ~2·10⁹ operations — hours, not seconds. Anything with an exponent that
   large is asking for a logarithmic number of operations. Two details ride along: `n` can be
   **negative**, and `n = −2³¹` is the classic trap, because `-n` overflows a 32-bit int. In
   Python it does not, but I want to say that rather than benefit from it silently.
2. *First idea: `result = 1; for _ in range(abs(n)): result *= x`.* Obviously too slow, and I
   reject it in one line. The interesting wrong turn is the one I make while *fixing* it:
   `return myPow(x, n//2) * myPow(x, n//2)`. It reads like a halving — the argument shrinks
   by half! — but it calls the **same subproblem twice**, so the recurrence is
   `T(n) = 2T(n/2) + O(1) = Θ(n)`: I have rewritten the linear loop as a recursion tree with
   n leaves and gained nothing. Measured: **4,194,303** bodies at `n = 2²⁰` versus 21.
   Halving the argument is worthless if you double the calls.
3. *Second idea: compute `half` once and square it.* Now the recurrence is
   `T(n) = T(n/2) + O(1) = Θ(log n)` — one branch, no combine. Odd `n` needs one extra factor
   of `x` multiplied back in, because `n // 2` floored one away. Same identity, and the only
   change is that I stopped asking for the same answer twice.
4. *The pattern fires:* cue is an exponent up to 2³¹ or 10¹⁸ over an operation I can
   re-bracket — and associativity is the *only* requirement, which is why the same code gives
   modular exponentiation and O(log n) Fibonacci by matrix power. Two base-case decisions now
   decide correctness outright. `n == 0` must return `1.0`, the **identity** of the operation:
   a wrong base is *squared* on the way back up, so `return x` gives 8.0 at `n = 1` and
   67,108,864 at `n = 10` — the error compounds instead of staying a constant factor. And I
   split as `n//2`, never `n − n//2`, which at `n = 1` is `1` again and hangs on
   `RecursionError` instead of returning 8.0.

**b. Brute force.** `result = 1; for _ in range(abs(n)): result *= x` — O(n) multiplications.
At `n = 2³¹` that is 2·10⁹ operations: hours.

**c. The key observation.** `x^n = (x^(n/2))^2`. One multiplication removes half the exponent.

**d. Derivation.** From the identity, `T(n) = T(n/2) + O(1)` = Θ(log n) — master case 2 with
`a = 1, b = 2, c = 0, f(n) = Θ(1) = Θ(n^0)`. The iterative version is the same recursion with
the invariant `result · x^n` held constant.

**e. Dry run** on `myPow(2.0, 13)`; `13 = 1101₂`:

| step | `n` (binary) | `n & 1` | `x` before | `result` before | action | `result` after | `x` after | `n` after |
|---|---|---|---|---|---|---|---|---|
| 1 | 13 (`1101`) | 1 | 2 | 1 | `result *= x` | 2 | 4 | 6 |
| 2 | 6 (`110`) | 0 | 4 | 2 | — | 2 | 16 | 3 |
| 3 | 3 (`11`) | 1 | 16 | 2 | `result *= x` | 32 | 256 | 1 |
| 4 | 1 (`1`) | 1 | 256 | 32 | `result *= x` | **8192** | 65536 | 0 |

`8192 = 2¹³`. ✓ Read the `result` column: `2¹ · 2⁴ · 2⁸`, exactly the set bits of 13.

**f. Final code** — both forms above, verified against `x ** n` on 3000 random `(x, n)` pairs
and on the edge cases `n = 0`, `n = −2³¹` (`myPow(2.0, -2**31) == 0.0` by underflow, which is
what LeetCode expects, and `myPow(1.0, -2**31) == 1.0`).

**g. Complexity.** Time **Θ(log n)**: the exponent is halved every iteration, so the loop runs
`⌊log₂|n|⌋ + 1` times with O(1) work each. Measured: `myPow(x, 10⁹)` performs **43**
multiplications versus 1,000,000,000 for the naive loop. Space **O(1)** iterative, **O(log n)**
recursive (stack depth = number of halvings).

### 5. Correctness / invariant proof

*Iterative.* Invariant `I: result · x^n = x₀^n₀` where `x₀, n₀ ≥ 0` are the values entering the
loop.

*Initialisation:* `result = 1`, `x = x₀`, `n = n₀` ⇒ `1 · x₀^n₀ = x₀^n₀`. ✓

*Maintenance:* let the iteration start with `(result, x, n)` satisfying `I`. Write `n = 2q + b`
with `b = n & 1`.
- If `b = 1`: after `result' = result·x`, `x' = x²`, `n' = q`, we get
  `result'·x'^n' = result·x·(x²)^q = result·x^(2q+1) = result·x^n = x₀^n₀`. ✓
- If `b = 0`: `result' = result`, and `result'·x'^n' = result·(x²)^q = result·x^(2q) =
  result·x^n = x₀^n₀`. ✓

*Termination:* `n` strictly decreases (`n >>= 1` with `n ≥ 1`) and is a non-negative integer.

*Postcondition:* `n = 0` ⇒ `result · x^0 = result = x₀^n₀`. ∎

The negative case is handled once by `x, n = 1/x, -n`, using `x^(−n) = (1/x)^n`, valid for
`x ≠ 0` — and the constraints guarantee `x ≠ 0` whenever `n < 0`.

### 6. Common mistakes, with concrete counterexamples

**M1 — Two recursive calls.** `myPow(x, n//2) * myPow(x, n//2) * (x if n%2 else 1)` — correct
output, but `T(n) = 2T(n/2) + O(1)` = **Θ(n)** calls. Measured: **4,194,303** bodies for
`n = 2²⁰`, versus 21 for the single-call version. At `n = 2³¹` it is a TLE.

**M2 — Splitting `n` into `n//2` and `n - n//2`.** For odd `n`, `n - n//2` equals
`(n+1)//2`, and at `n = 1` that is `1` again — the recursion never shrinks.
`myPow_hangs(2.0, 3)` raises **`RecursionError`**; right answer **8.0**. (Verified.) The
lesson from 0.3: *every* recursive call must be on a strictly smaller argument, and "smaller"
must be checked at the boundary, not in the middle.

**M3 — `if n == 0: return x`.** The wrong base case is *squared* on the way back up, so the
error compounds rather than staying a constant factor. Measured on the recursive version:
`n = 1` → **8.0** (right: 2.0); `n = 2` → **64.0** (right: 4.0); `n = 4` → **4096.0**
(right: 16.0); `n = 10` → **67,108,864.0** (right: 1024.0). The base case must be the
**identity element** of the operation — `1.0` for multiplication, `0` for addition, the
identity matrix for matrix power.

**M4 — Negating inside the recursion.** `return 1 / myPow(x, -n)` placed after the `n == 0`
check but reached repeatedly (e.g. by re-testing `n < 0` in a loop) can flip the sign forever.
Handle the sign exactly once, at the entry.

**M5 — `n % 2` on negative `n` in Python.** `(-3) % 2 == 1` in Python (unlike C's `-1`), so
odd/even tests survive — but `-3 // 2 == -2`, not `-1`, so the exponent grows in magnitude and
the recursion diverges. Normalise the sign first, always.

### 7. Interview variations

- **Modular exponentiation** `a^b mod m` — multiply modulo `m` at each step; this is Python's
  built-in `pow(a, b, m)`, which you should name.
- **Matrix power / Fibonacci in O(log n)** — replace `*` with 2×2 matrix multiply;
  `[[1,1],[1,0]]^n` has `F(n)` in a corner.
- **`x^n` where `n` is given as a binary string** — read the string left to right and use
  `result = result² · x^bit` (the "left-to-right" square-and-multiply).
- **Integer `sqrt` / n-th root** — binary search on the answer → **08**.
- **Apply a linear recurrence `n` times** — matrix exponentiation; the same halving.
- **Avoid recursion entirely** — the iterative version; note that it is not a *tail* recursion
  converted, but the invariant rewritten.

### 8. Practice problems — no solutions

*Entry ticket:* 50 Pow(x, n) · 231 Power of Two
*Core:* 372 Super Pow · 1922 Count Good Numbers · 509 Fibonacci Number (in O(log n))
*Stretch:* 1220 Count Vowels Permutation · 552 Student Attendance Record II

---

## Pattern 8 — Recursion on trees: "what do I need from my children?"

### 1. Intuition, no code

A tree is a recursive data structure, so tree algorithms are recursions whose split is given
to you for free: `node` splits into `node.left` and `node.right`, which are **disjoint** and
strictly smaller. There is no split step to design and no partition to prove. All the design
effort goes into one question:

> **What is the smallest piece of information my parent needs from me?**

Crucially, that is often **not** the answer to the problem. For "diameter", the parent does
not need the child's diameter — it needs the child's *depth*, so it can form a path that bends
at itself. The diameter is recorded on the side.

That split — **return what parents need, record what the problem asks** — is the single most
transferable idea in tree problems. Once you name the two quantities, the code is four lines.

### 2. Recognition

Every tree problem is this pattern; the question is which of three sub-shapes:

| Sub-shape | The parent needs | Example |
|---|---|---|
| **Pure return** | the same quantity the problem asks for | LC 104 max depth, LC 226 invert, LC 100 same tree |
| **Return one, record another** | a *different* quantity | LC 543 diameter, LC 124 max path sum, LC 250 univalue subtrees |
| **Return a bundle** | several quantities at once | LC 98 validate BST (min, max, valid), LC 110 balanced (height, balanced) |

The trigger for "return one, record another" is: **the answer can be realised at any node, not
just the root, and it involves a shape (a bend, a junction) that the parent cannot extend.**

**Looks applicable, is not:** *LC 297 Serialize and Deserialize Binary Tree*, and more sharply
*LC 863 All Nodes Distance K in Binary Tree*. The latter needs information to flow **upward
then back down** (a node's distance-k set includes nodes through its parent), which pure
bottom-up recursion cannot express. Add parent pointers and BFS, or do two passes → **18**.

### 3. Minimal template, derived from the invariant

**Invariant, stated as two sentences** — this is the whole method:

> **RETURNS:** *(one sentence, precise about units)* — what a parent can use.
> **RECORDS:** *(one sentence)* — the answer, updated at every node.

For diameter: RETURNS = "the number of **nodes** on the longest downward path from `node`";
RECORDS = "the largest `L + R` seen, which is a count of **edges**".

- Base `node is None`: 0 nodes on a downward path. Consistent with "returns node count".
- `best = max(best, L + R)`: a path bending at `node` uses `L` nodes down-left and `R` down-right;
  its **edge** count is `L + R` (the `L` nodes contribute `L` edges from `node` downward, same
  right). The problem asks for edges, so no `+1` and no `+2`.
- `return 1 + max(L, R)`: a parent can only continue through **one** child — that is the whole
  reason the returned quantity differs from the recorded one.

```python
def diameterOfBinaryTree(root):
    best = 0
    def depth(node):
        """RETURNS: number of nodes on the longest downward path from node.
        RECORDS:  the longest through-node path (in edges) seen so far."""
        nonlocal best
        if node is None:
            return 0
        L = depth(node.left)
        R = depth(node.right)
        best = max(best, L + R)        # L edges down-left + R edges down-right
        return 1 + max(L, R)           # a parent can use only ONE side
    depth(root)
    return best
```

### 4. Worked example — LC 543 Diameter of Binary Tree (Easy, but the template is not)

**a. Statement.** The diameter is the length of the longest path between **any** two nodes,
measured in **edges**; the path need not pass through the root. Constraints: `1 ≤ n ≤ 10⁴`,
`−100 ≤ node.val ≤ 100`.

`n ≤ 10⁴` matters: a degenerate (linked-list-shaped) tree of 10⁴ nodes gives recursion depth
10⁴, which **exceeds CPython's default limit of 1000**. Online judges usually raise the limit,
so this passes there and blows up in your own process; in a real system, convert per 0.7.

**Thought process — what actually goes through your head, in order:**

1. *"The longest path between **any** two nodes", measured in **edges**, "need not pass
   through the root".* Two phrases do all the work. "Any two nodes" means the answer can be
   realised anywhere in the tree, so anything that only inspects the root is wrong by
   construction. "Edges" I write down explicitly and immediately, because every quantity here
   is off by one otherwise, and a one-node tree must answer **0**. I also note `n ≤ 10⁴`: a
   skewed tree recurses 10⁴ deep, past CPython's 1000-frame limit.
2. *First idea: for every node, compute `height(left) + height(right)` and take the max.* It
   is correct, and I can see why — but each `height` call walks an entire subtree, so the
   total is O(n·h), which is **O(n²)** on exactly the skewed tree the constraints allow. The
   waste is specific and nameable: heights get recomputed once per ancestor. *Second wrong
   turn, the classic one:* try to make the recursion **return the diameter** —
   `return max(L, R, L + R)`. It type-checks, it looks like a clean bottom-up recursion, and
   on `[1,2,3,4,5]` it returns **0** instead of 3. Nothing ever grows, because the parent
   receives a diameter where it needed a *depth* to build on.
3. *Second idea: notice that the post-order visit already has what I need.* At the instant I
   hold both children's heights, I also hold the best path **bending at this node** — it is
   just `L + R`. So one traversal computes the height once per node and records the bend on
   the side. The two quantities are different, and that is not a wart; it is the design.
4. *The pattern fires:* the cue is "the answer can be realised at any node, and it involves a
   shape — a bend — that the parent cannot extend". That forces the split **return what
   parents need, record what the problem asks**: RETURNS the number of nodes on the longest
   downward path (a parent can only continue through *one* child), RECORDS `max(best, L + R)`
   in a closure. I write both sentences in the docstring with their units, then check them on
   the one-node tree — mixing the conventions (0 for `None` but recording `L + R + 1`) gives
   4 instead of 3 there, and 1 instead of 0.

**b. Brute force.** For every node, compute `height(left) + height(right)` and take the max.
Each `height` call is O(size of subtree), so the total is O(n·h) — **O(n²)** on a skewed tree,
O(n log n) on a balanced one.

**c. The key observation.** The brute force recomputes heights. But a single post-order pass
computes each node's height exactly once, and *at the moment you have both children's heights
you also have the best path bending at this node*. So compute both in one traversal.

**d. Derivation.** Every path in a tree has a unique **highest** node (the one closest to the
root). Classify paths by that node. A path whose highest node is `v` goes down at most one
step into `v.left` and at most one step into `v.right`, and its edge count is
`depth(v.left) + depth(v.right)`. Maximising over all `v` is therefore exhaustive — and each
term is available during the post-order visit of `v`.

**e. Dry run** on `[1, 2, 3, 4, 5]` (root 1; left 2 with children 4, 5; right 3). Post-order:

| visit | node | `L = depth(left)` | `R = depth(right)` | `L + R` | `best` after | returns `1 + max(L,R)` |
|---|---|---|---|---|---|---|
| 1 | 4 | 0 | 0 | 0 | 0 | 1 |
| 2 | 5 | 0 | 0 | 0 | 0 | 1 |
| 3 | 2 | 1 | 1 | 2 | **2** | 2 |
| 4 | 3 | 0 | 0 | 0 | 2 | 1 |
| 5 | 1 | 2 | 1 | 3 | **3** | 3 |

Answer **3** — the path `4 → 2 → 1 → 3` (or `5 → 2 → 1 → 3`), which does *not* consist of the
returned values anywhere; it is only ever visible in the `best` column.

**f. Final code** — the template above, plus LC 124, the harder sibling (both verified against
exhaustive brute forces: diameter on 600 random trees, max-path-sum against an
all-simple-paths enumeration on 300 random trees):

```python
def maxPathSum(root):
    best = float('-inf')
    def gain(node):
        """RETURNS: best sum of a downward path that STARTS at node.
        RECORDS:  best sum of any path, which may bend at node."""
        nonlocal best
        if node is None:
            return 0
        L = max(gain(node.left), 0)    # a negative branch is worth not taking
        R = max(gain(node.right), 0)
        best = max(best, node.val + L + R)
        return node.val + max(L, R)
    gain(root)
    return best
```

**g. Complexity.** Time **O(n)** — each node is visited exactly once and does O(1) work
(the brute force's O(n²) came entirely from recomputing heights). Space **O(h)** for the
recursion stack: **O(log n)** balanced, **O(n)** skewed — and the skewed case is the one that
raises `RecursionError` in plain CPython.

### 5. Correctness / invariant proof

*Claim 1 (`depth` is correct):* by induction. `depth(None) = 0` nodes. For a node, the longest
downward path is the node itself plus the longer of the two children's longest downward paths
⇒ `1 + max(L, R)`. ✓

*Claim 2 (`best` is the diameter):* Every path in a tree is uniquely determined by its two
endpoints and passes through a unique **apex** — the node on the path closest to the root.
(Uniqueness: a tree path is the union of two root-ward chains that meet at their LCA; the LCA
is the apex.) Partition all paths by apex. For apex `v`, the path descends into at most one of
`v`'s subtrees on each side, so its length in edges is at most
`depth(v.left) + depth(v.right)`, and that bound is attained by taking the longest downward
path on each side. The algorithm evaluates exactly `depth(v.left) + depth(v.right)` at every
`v`, so `best` is the max over all apexes = the max over all paths. **No path is missed
because every path has an apex, and every node is visited.** ∎

*For LC 124* the same apex argument runs, with one addition: because values may be negative, a
downward path may be worth **not** taking, so the contribution of a side is `max(gain, 0)` —
the empty extension is always available. Clamping is sound because a path may legally consist
of `node` alone.

### 6. Common mistakes, with concrete counterexamples

**M1 — Returning the answer instead of what the parent needs.**
```python
def f(node):
    if node is None: return 0
    L = f(node.left); R = f(node.right)
    return max(L, R, L + R)              # tries to return the diameter
```
Input `[1,2,3,4,5]` → **wrong output 0**, right answer **3**. (Verified.) Nothing ever grows,
because the function never returns a depth for a parent to build on.

**M2 — Mixing the two depth conventions.** Returning 0 for `None` (node count) but recording
`L + R + 1` (which is right only if `None` returns −1, the edge convention). Input
`[1,2,3,4,5]` → **wrong output 4**, right answer **3**; and on the single node `[1]` it gives
**1** instead of **0**. (Verified.) Pick a convention, write it in the docstring, and check it
on the one-node tree.

**M3 — LC 124 without `max(..., 0)`.** Input `[2,-1,-2]` → **wrong output −1**, right answer
**2**. (Verified.) Without clamping, the root is forced to absorb both negative children.

**M4 — LC 124 initialised to `0`.** Input `[-3]` → **wrong output 0**, right answer **−3**.
The path must be non-empty; seed with `−inf`.

**M5 — Assuming the answer passes through the root.** Any solution shaped like
`depth(left) + depth(right)` *at the root only* fails on a tree whose longest path sits
entirely inside one subtree — e.g. root `1` with a right child only, and a wide left subtree.

**M6 — Recursion depth.** On a 10⁴-node skewed tree the recursive version raises
`RecursionError` under CPython's default limit of 1000. (Verified on a 4000-node chain.)

### 7. Interview variations

- **Diameter in *nodes* rather than edges** — return `1 + max(L, R)` and record `L + R + 1`.
- **N-ary tree diameter (LC 1522)** — keep the two largest child depths instead of `L` and `R`.
- **Diameter with edge weights** — replace `1 +` with `w +` and `L + R` with `L + R` over
  weighted depths.
- **Return the actual path, not the length** — record `(length, endpoint)` pairs and rebuild,
  or store parent pointers.
- **LC 124 with the requirement that the path has ≥ 2 nodes** — record
  `node.val + L + R` only when at least one side is non-empty.
- **LC 110 Balanced Binary Tree** — return `-1` as a sentinel for "already unbalanced" so the
  recursion short-circuits; a *bundle* return (`(height, is_balanced)`) is the cleaner form.
- **LC 98 Validate BST** — the parent must pass **down** a `(low, high)` window; this is the
  accumulator shape from 0.4, not the return shape. Doing it bottom-up requires returning
  `(min, max, valid)` — a bundle.
- **Iterative version** — the transformation of 0.7, or an explicit post-order with a
  `last_visited` pointer.

### 8. Practice problems — no solutions

*Entry ticket:* 104 Maximum Depth of Binary Tree · 226 Invert Binary Tree · 100 Same Tree
*Core:* 543 Diameter of Binary Tree · 110 Balanced Binary Tree · 98 Validate Binary Search Tree · 236 Lowest Common Ancestor of a Binary Tree · 863 All Nodes Distance K in Binary Tree
*Stretch:* 124 Binary Tree Maximum Path Sum · 968 Binary Tree Cameras · 337 House Robber III · 1372 Longest ZigZag Path in a Binary Tree

---

## Pattern 9 — Vote and verify: D&C when the combine step must re-check

### 1. Intuition, no code

Sometimes the two halves each produce a *candidate*, and the combine step cannot simply pick
one — it has to **verify**. The majority element is the canonical case: if a value is the
majority of the whole array, it must be the majority of at least one half (if it were ≤ half
in both, it would be ≤ half overall). So the true answer is always among the two candidates —
but which one requires counting.

Note what the combine step buys and costs: it is O(n) counting work, which is why this is
O(n log n) and not O(n). The pattern is worth knowing not because it is the best solution to
LC 169 (Boyer-Moore is O(n), O(1)) but because **"each half proposes a candidate, the parent
verifies"** is a shape that recurs where no O(n) trick exists.

### 2. Recognition

Legal when the answer for the whole is **guaranteed to appear as the answer for at least one
half**, and verifying a candidate against the whole range is cheap. That guarantee is a
pigeonhole argument you must actually state.

**Looks applicable, is not:** *"the element appearing more than n/3 times"* (LC 229) via the
same D&C — the pigeonhole still works (a >n/3 element is >n/3 in at least one half) but there
can be **two** answers, so each call must return a *set* of up to 2 candidates and the parent
must verify up to 4. Doable, but the Boyer-Moore generalisation with two counters is simpler.
And for "> n/k" with variable k, the candidate set grows to k−1 and the D&C loses its shape.

### 3. Minimal template, derived from the invariant

**Invariant:** *`go(lo, hi)` returns the majority element of `nums[lo..hi]` if one exists;
if none exists, it returns **some** element of the range (unspecified which).*

That weakened contract is essential and is where people go wrong: a half may have no majority,
so the function cannot promise one. The parent's verification is what repairs it.

- Base `lo == hi`: a one-element range's majority is that element.
- `if l == r: return l` — both halves agree; that value occurs > half of each half, hence >
  half of the whole; no counting needed. This shortcut is what keeps the constant low.
- Otherwise count both over `[lo, hi]` and return the larger. The pigeonhole (below) says the
  true majority, if it exists, is `l` or `r`.

```python
def majorityElement_dc(nums):
    def go(lo, hi):
        """The majority element of nums[lo..hi], or an element that is
        majority in one half if one exists at all."""
        if lo == hi:
            return nums[lo]
        mid = (lo + hi) // 2
        l = go(lo, mid)
        r = go(mid + 1, hi)
        if l == r:
            return l                                   # agreement: no counting needed
        lc = sum(1 for i in range(lo, hi + 1) if nums[i] == l)
        rc = sum(1 for i in range(lo, hi + 1) if nums[i] == r)
        return l if lc > rc else r
    return go(0, len(nums) - 1)
```

### 4. Worked example — LC 169 Majority Element (Easy)

**a. Statement.** Return the element that appears **more than ⌊n/2⌋** times. Constraints:
`1 ≤ n ≤ 5·10⁴`, `−10⁹ ≤ nums[i] ≤ 10⁹`, and **the majority element always exists**.
Follow-up: O(n) time, O(1) space.

The guarantee that it exists is what lets both algorithms skip a final verification pass. Drop
it and both need one.

**Thought process — what actually goes through your head, in order:**

1. *"More than ⌊n/2⌋ times", and — the line that matters most — "the majority element **always
   exists**".* That guarantee is not decoration: it is what lets any solution skip a final
   verification pass, and I make a mental note that if it were absent, every approach below
   would need one. The follow-up asks for O(n) time and **O(1) space**, which tells me the
   hash-map answer is expected to be stated and then beaten.
2. *First idea: `Counter(nums).most_common(1)`.* O(n) time — but O(n) **space**, so it loses
   on the exact axis the follow-up names. Sorting and taking `nums[n//2]` is O(1) extra space
   but O(n log n). Both are fine to say; neither is the answer. *Then the wrong turn that
   teaches the pattern:* I try D&C with the obvious contract, "each half returns **its**
   majority element". I get as far as `[2,2,1,1]` and it collapses — that range has **no**
   majority (2 and 1 each appear twice), so the contract is unsatisfiable and any version that
   asserts, or short-circuits, or trusts a half outright is simply wrong.
3. *Second idea: weaken the contract until it is true.* A call returns the majority *if one
   exists*, and otherwise **some** element of the range, unspecified which. Now the pigeonhole
   argument does the real work: if `x` is the majority of the whole, it cannot occur ≤ half
   the time in *both* halves — the totals would sum to ≤ n/2 — so it is the majority of at
   least one half, and therefore it is one of the two returned candidates. Crucially the lemma
   says the answer is *among* them and nothing about **which**, so the parent has to count
   both over the whole range. "Trust the bigger half" is not the lemma: `[2,1,1]` returns 2
   instead of 1.
4. *The pattern fires:* cue is "each half proposes a candidate and the parent must re-check" —
   vote and verify, worth knowing not because it wins here but because that shape recurs where
   no linear trick exists. Which means staying honest about the cost: the verification counts
   O(n) at **every** level, so this is O(n log n), not O(n). Boyer-Moore is the real answer to
   the follow-up, and there the statement order is load-bearing — reset the candidate when
   `count == 0` **before** updating the count, or the candidate you just picked is immediately
   decremented.

**b. Brute force.** `collections.Counter(nums).most_common(1)` — O(n) time, **O(n) space**;
or sort and take `nums[n//2]` — O(n log n) time, O(1) extra space (in-place sort). Both are
fine answers; the follow-up asks you to beat the space.

**c. The key observation (pigeonhole).** If `x` occurs > n/2 times in the whole array, it
cannot occur ≤ half the time in *both* halves — otherwise its total count would be
≤ `⌊n/2⌋`. So it is the majority of at least one half.

**d. Derivation.** Recurse; each half returns its candidate. If they agree, done. If not, the
true majority (which exists by the observation) is one of them, so count both and pick.

**e. Dry run** on `[2, 2, 1, 1, 1, 2, 2]` (answer 2):

| range | left cand | right cand | agree? | counts over the range | returns |
|---|---|---|---|---|---|
| `[0,1]` = `2,2` | 2 | 2 | ✓ | — | 2 |
| `[2,3]` = `1,1` | 1 | 1 | ✓ | — | 1 |
| `[0,3]` = `2,2,1,1` | 2 | 1 | ✗ | 2→2, 1→2 | **1** (tie broken toward the right) |
| `[4,5]` = `1,2` | 1 | 2 | ✗ | 1→1, 2→1 | **2** |
| `[6,6]` = `2` | — | — | — | — | 2 |
| `[4,6]` = `1,2,2` | 2 | 2 | ✓ | — | 2 |
| `[0,6]` | 1 | 2 | ✗ | 1→3, 2→4 | **2** ✓ |

Row 3 is the important one: the range `[0,3]` has **no** majority (2 and 1 each occur twice),
and the function returns `1` — a wrong "majority" for that range. That is allowed by the
weakened contract, and the top-level count fixes it.

**f. Final code** — the template above, plus Boyer-Moore for the follow-up (both verified on
800 generated arrays with a guaranteed majority):

```python
def majorityElement_bm(nums):
    count, cand = 0, None
    for x in nums:
        if count == 0:
            cand = x
        count += 1 if x == cand else -1
    return cand
```

**g. Complexity.**

- **D&C:** time **O(n log n)** — `T(n) = 2T(n/2) + O(n)` because the counting pass scans the
  whole range; master case 2. (The `l == r` shortcut is a constant-factor win only; the worst
  case still counts at every level.) Space **O(log n)** stack.
- **Boyer-Moore:** time **O(n)** — one pass, O(1) per element. Space **O(1)** — two variables.
  Strictly better, and the intended answer.

### 5. Correctness / invariant proof

*Pigeonhole lemma:* let `x` occur `c > ⌊n/2⌋` times in `nums[lo..hi]` of length `n`, split into
halves of lengths `n₁` and `n₂` with `n₁ + n₂ = n`, in which `x` occurs `c₁` and `c₂` times.
Suppose `x` is majority in neither: `c₁ ≤ n₁/2` and `c₂ ≤ n₂/2`. Then
`c = c₁ + c₂ ≤ (n₁ + n₂)/2 = n/2`, contradicting `c > ⌊n/2⌋ ≥ n/2 − 1/2`… more carefully,
`c > n/2` follows from `c > ⌊n/2⌋` for integer `c` and `n`, so `c ≤ n/2` is a contradiction. ∎

*Algorithm:* by induction. Base: a singleton's majority is itself. Step: if `nums[lo..hi]` has
a majority `x`, the lemma puts `x` as the majority of at least one half, and by induction that
half's call returns it (its contract promises the majority when one exists). So `x ∈ {l, r}`.
The counting pass computes the exact count of both over `[lo, hi]` and returns the larger,
which must be `x` since `x`'s count exceeds `n/2` and hence exceeds any other value's count.
If `nums[lo..hi]` has **no** majority, the contract only requires returning some element of
the range, which the code does. ∎

*Boyer-Moore:* invariant — *after processing a prefix, if `count > 0` then discarding
`count` copies of `cand` and an equal number of non-`cand` elements from the prefix leaves a
balanced multiset.* Each non-matching element cancels one `cand`; a true majority has more
copies than everything else combined, so it cannot be fully cancelled. ∎

### 6. Common mistakes, with concrete counterexamples

**M1 — Assuming each half has a majority.** Input `[2,2,1,1,1,2,2]`, sub-range `[0,3]` =
`[2,2,1,1]` has none; a version that asserts or short-circuits here is wrong. The contract
must be weakened, and the parent must verify.

**M2 — Counting over `range(lo, hi)` instead of `range(lo, hi + 1)`.** The range is
**inclusive** of `hi`, and dropping the last element silently changes which candidate wins.
Input `[2,2,1,1,2]` (majority 2, three times) → **wrong output 1**, right answer **2**.
(Verified by exhaustive search over all arrays of length ≤ 11 on a 3-symbol alphabet; this is
the smallest failing case.)

**M2b — Skipping the count and returning the candidate from the larger half.** "The left half
has at least as many elements, so trust it" is not the pigeonhole lemma. Input `[2,1,1]` →
**wrong output 2**, right answer **1**. (Verified.) The lemma says the answer is *among* the
two candidates; it says nothing about which.

**M3 — Using Boyer-Moore when the majority is not guaranteed.** Input `[1,2,3]` → returns
**3**, which is not a majority of anything; the D&C version also returns **3**. (Verified.)
Neither detects absence. If the guarantee is dropped, add a verification pass:
`return cand if nums.count(cand) > len(nums)//2 else -1`.

**M4 — `count += 1 if x == cand else -1` written before the `if count == 0` reset.** Order
matters: the reset must happen first, or the newly chosen candidate immediately gets
decremented. `[1,2,2]` → wrong candidate.

**M5 — Claiming the D&C is O(n).** It is O(n log n); the O(n) counting in the combine at every
level is not free.

### 7. Interview variations

- **LC 229 Majority Element II** (`> n/3`) — two counters, two candidates, and a mandatory
  verification pass because up to two answers exist and neither is guaranteed.
- **`> n/k` for general k** — k−1 counters (Misra–Gries), then verify all k−1.
- **Majority in a stream** — Boyer-Moore is already online; D&C is not.
- **Majority with only equality comparisons** (no hashing, no ordering) — Boyer-Moore still
  works; counting-based solutions do not.
- **Range majority queries** — this is where the D&C shape genuinely pays: a segment tree
  storing a candidate + count per node → **28**.

### 8. Practice problems — no solutions

*Entry ticket:* 169 Majority Element · 136 Single Number
*Core:* 229 Majority Element II · 1150 Check If a Number Is Majority Element in a Sorted Array
*Stretch:* 1157 Online Majority Element In Subarray

---

# Part 3 — When divide-and-conquer is the wrong tool

This is the boundary the whole file exists to draw.

## 3.1 The test: is the call graph a tree or a DAG?

Write the recursive calls your definition makes. Ask: **can two different call paths reach the
same subproblem?**

| | Subproblem graph | Every subproblem solved | Complexity method | Fix |
|---|---|---|---|---|
| **Divide and conquer** | a **tree** | exactly once | recursion tree / master theorem | none needed |
| **DP** | a **DAG** | many times, redundantly | **states × work per state** | memoise or tabulate |

Measured, side by side, on the same machine:

| Recursion | Distinct subproblems | Bodies executed (plain) | Verdict |
|---|---|---|---|
| `merge_sort` on n = 1024 | 2047 | **2047** = 2n − 1 | tree — nothing to memoise |
| `fib(24)` | 25 | **150,049** | DAG — memoise |
| `paths(10,10)` (grid paths) | 121 | **369,511** | DAG — memoise |
| `diffWaysToCompute` on 10 operands | 54 | **41,990** | DAG — memoise |

The signature of a DAG is the ratio in that table. `merge_sort`'s ratio is 1. `fib`'s is
6,000. Anything far from 1 means you are recomputing.

## 3.2 Why the split matters structurally

D&C splits at **one** point (`mid`), producing subproblems that are *disjoint intervals*. Two
different call paths reach different intervals — hence a tree.

DP recursions split at **every** point, or on overlapping ranges, or on state that is not an
interval. `paths(i,j)` calls `paths(i−1,j)` and `paths(i,j−1)`, and *both* call
`paths(i−1,j−1)` — one subproblem, two parents. The instant a subproblem has two parents you
have a DAG.

**The tell in the problem statement:** D&C splits are *positional* ("the left half"), DP splits
are *decisional* ("take this element or not", "cut here or there"). Decisions accumulate into
states that different decision sequences can reach.

## 3.3 The three outcomes when you memoise a D&C

1. **Nothing changes** (merge sort, quickselect, LC 23, LC 50). The cache never hits. You have
   added memory and a hash for nothing. *Do not memoise a genuine D&C.*
2. **Exponential → polynomial** (fib, grid paths, edit distance, LIS). This is DP; the file for
   it is **23**/**24**.
3. **Recomputation removed but output still exponential** (LC 241, LC 95). Memoising cuts
   41,990 bodies to 54, but the answer is still 4,862 values because the *output* is Catalan.
   Memoisation cannot beat an exponential output — only an exponential *process*.

Knowing which of the three you are in is the difference between "I'd memoise this" as a
reflex and as a decision.

## 3.4 The reverse mistake: reaching for DP when D&C suffices

Equally common, and more costly in interviews. If the subproblems are disjoint intervals, a
memo table is pure overhead — a `dict` lookup per call, plus O(number of states) memory that
you will never re-read. LC 53 is the trap: it *has* an O(n) DP (Kadane) and an O(n log n) D&C,
and it also has a tempting `dp[i][j]` formulation over all subarrays that is O(n²) in both time
and space and strictly worse than either. When the recursion's subproblems partition the
input, stop; you are done.

---

# Pattern-to-signal summary

| # | Pattern | Signal in the statement | Combine step | Complexity |
|---|---|---|---|---|
| 1 | Sort-and-count | "count pairs `i<j` with …" | count cross pairs on sorted halves, monotone pointer | O(n log n) — `2T(n/2)+O(n)` |
| 2 | Partition-and-discard | "k-th largest", "median", "top k" | none — one branch survives | expected O(n), worst O(n²) |
| 3 | Binary search | "sorted", "O(log n) required" | none — one branch survives | O(log n) — `T(n/2)+O(1)` |
| 4 | Split at midpoint | "contiguous subarray/substring", "crossing the middle" | best suffix + best prefix | O(n log n) — `2T(n/2)+O(n)` |
| 5 | Split at every operator | "all possible results / ways to parenthesise" | Cartesian product of the two sides | Catalan; memoise for O(n²) states |
| 6 | Tournament | "merge k …", "combine k …" | pairwise merge, log k rounds | O(N log k) |
| 7 | Halve the exponent | "x^n with n ≤ 2³¹", "after n steps" | square and multiply | O(log n) |
| 8 | Tree recursion | any tree | return what parents need, record the answer | O(n) time, O(h) stack |
| 9 | Vote and verify | "majority", "appears more than n/k times" | count both candidates over the whole range | O(n log n) |

# The five mistakes most likely to cost points

1. **Writing the recursion before writing the contract.** If you cannot say in one sentence
   what the call returns — with units — the combine step will be guesswork and the interviewer
   will watch you flail. Say the sentence out loud before typing.
2. **Returning the answer instead of what the parent needs** (Pattern 8, M1). `[1,2,3,4,5]` →
   diameter **0** instead of **3**. Name the two quantities separately; write both in the
   docstring.
3. **Overlapping halves or a non-shrinking argument.** `go(mid, hi)` instead of
   `go(mid+1, hi)`; `myPow(x, n - n//2)` at `n = 1`. Both give `RecursionError`, not a wrong
   answer, so they look like "a bug" rather than "a design error" — but the fix is always at
   the level of the contract's termination argument.
4. **Seeding an extremum at 0 instead of −inf** (Pattern 4, M1/M2). `[-3,-1,-2]` → **0**
   instead of **−1**. The empty candidate is not always legal; the base case is where you say so.
5. **Getting the complexity story wrong.** Saying O(n log n) for `T(n) = T(n/2) + O(n)` (it is
   O(n)); saying O(n) worst case for quickselect (it is expected); saying the heap beats the
   tournament for LC 23 (both are O(N log k)). Every recurrence in this file has a one-line
   reason — give the reason, not just the bound.

---

## Related files

The counting rules these recurrences rely on, plus the benchmarked Python costs behind
"slicing is O(k)" → **01**. How to decide *which* pattern before writing anything → **00**.
Binary search in full, including binary-search-on-the-answer → **08**. Where recursion becomes
DP, and the memoise-or-tabulate decision → **23** (linear/knapsack/grid) and **24** (interval,
tree, bitmask). Recursion with undo, which is the same contract plus state restoration →
**17** (backtracking). Trees and BSTs in depth → **18**. Heaps, for the LC 23 alternative →
**13**. Range-query structures that store D&C combine results at every node → **28**.
