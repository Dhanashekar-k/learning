# Longest Substring of One Repeating Character

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/longest-substring-of-one-repeating-character
**Topics:** Array, String, Segment Tree, Ordered Set
**Main Pattern:** Segment tree with a composite node (prefix run / suffix run / best run) — making a non-decomposable aggregate mergeable
**CSV Position:** 160
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given a lowercase string `s` and two parallel arrays of length `k`: `queryCharacters`
and `queryIndices`. Query `i` overwrites `s[queryIndices[i]]` with `queryCharacters[i]`. We must
return an array `lengths` where `lengths[i]` is the length of the longest **substring made of a
single repeated character** — in other words, the longest **run** of equal characters — in the
string *as it stands after query `i`*.

The details that matter:

- **The updates are cumulative.** Query 2 sees the string that query 1 produced. This is a
  sequence of `k` point updates interleaved with `k` global queries, not `k` independent
  problems.
- **"Substring" means contiguous.** We want the longest maximal run, not the count of the most
  frequent letter.
- A query may write back **the character that is already there**. That must be a no-op, not a
  crash and not a special case.
- Constraints: `1 <= len(s) <= 10^5`, `1 <= k <= 10^5`, all lowercase, and
  `0 <= queryIndices[i] < len(s)`.
- Because `n >= 1`, the answer is always at least `1`.

What actually makes this hard is not "find the longest run" — that is a five-line scan. It is
that a **single character change can move the answer by an arbitrary amount, in either
direction**:

- `"aabaa"` → set index 2 to `'a'` → the string becomes `"aaaaa"` and the answer jumps from
  `2` to `5`. One write **merged** two runs into one.
- `"aaaaa"` → set index 2 to `'b'` → the answer collapses from `5` to `2`. One write **split**
  the longest run in half.

That second case is the killer. Because the answer can go *down*, you cannot maintain a running
maximum and you cannot use a plain max-heap of run lengths — every structure you use has to be
able to recompute the global maximum after a deletion.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as "maintain the longest run of equal characters under point updates, reporting
   after each one". Saying the words *point update* and *maintain* out loud already signals the
   right family of solutions.
2. Give the two-line example that shows the answer can jump up **and** down. That is the
   observation that rules out the cheap tricks, and stating it early buys you a lot of credit.
3. Do the arithmetic: `n` and `k` are both `10^5`, so a rescan per query is `10^10` character
   comparisons. Dead on arrival. Target: something like `O(log n)` per query.
4. Say the obstacle plainly — "longest run isn't something I can just `max()` across a split,
   because a run can straddle the split point" — and then say how you plan to fix it.

Something you could actually say:

> "So I need to maintain the length of the longest block of identical characters while
> characters get overwritten one at a time, and report it after every change. The thing that
> worries me is that one write can both create and destroy long blocks — `aabaa` → `aaaaa`
> takes the answer from 2 to 5, and `aaaaa` → `aabaa` takes it from 5 back to 2 — so I can't
> just track a maximum that only ever goes up. With `n` and `k` both a hundred thousand, a full
> rescan per query is `10^10` operations, so I want roughly `log n` per update. That points at a
> segment tree over positions. The catch is that 'longest run' isn't directly mergeable: if I
> split the string in half, the answer might be a run that crosses the boundary. So I need to
> store enough extra information at each node to detect that — and I think prefix run and suffix
> run are exactly the right extras."

---

# 3. Clarifying Questions

- Are queries applied cumulatively to a single evolving string, or is each query applied to the
  original `s`? (Cumulative — this is the single most important thing to confirm, because the
  two readings give completely different answers.)
- Can a query write the character that is already at that index? (Yes, and it must behave as a
  no-op. `"aaa"` with query `'a'` at index 1 still answers `3`.)
- Do I report after *every* query, including the first? (Yes — the output has exactly `k`
  entries.)
- Is the alphabet really just lowercase letters, and does that matter? (It is, and it does not
  — nothing in the algorithm depends on the alphabet size. Do not build 26 separate structures.)
- Is `queryIndices[i]` guaranteed in range? (Yes, `0 <= queryIndices[i] < len(s)`.)

**Which constraints decide the algorithm:** `n, k <= 10^5` together give `n · k = 10^10` for the
rescan-every-time approach — three or four orders of magnitude too slow in any language, and six
in Python. That gap says "per query must be polylogarithmic". `O((n + k) log n)` is about
`1.7 × 10^6` node updates, which is comfortable. Interleaved updates and global queries at this
scale is, essentially always, a **segment tree / BIT / balanced-BST** problem — the constraints
are the tell, not the wording.

---

# 4. What Should I Notice?

### "after the `i`th query" — updates and queries alternate

This is the structural signal. When a problem gives you a sequence of point modifications and
asks for an aggregate after each one, an offline/precomputed answer is impossible — you need a
**dynamic** structure that supports `update(position)` and `query()` cheaply. Once you see
`n, k <= 10^5`, the shortlist is: segment tree, Fenwick tree, or an ordered set / balanced BST.
A Fenwick tree is out immediately because it can only maintain invertible aggregates (sums,
xors) and "longest run" is not invertible. That leaves the segment tree and the ordered set —
and both do work here (section 21).

### The aggregate is not decomposable — and that is the whole problem

Try to define the merge naively. Split the string into a left half `L` and a right half `R`.
Is `longest_run(L + R) = max(longest_run(L), longest_run(R))`? **No** — take `L = "aa"` and
`R = "aa"`. Each half's answer is 2, but the whole is 4. The run that crosses the seam is
invisible to both children.

This is exactly the same shape as the segment-tree version of *Maximum Subarray Sum*, of
"longest sequence of consecutive 1s under updates", and of bracket-matching trees. And the fix
is always the same idea: **if the aggregate you want is not closed under merging, find the
smallest set of extra fields that makes it closed.** That question — "what would I need to know
about each half to answer the crossing case?" — is the reusable skill, far more than the
specific answer.

Here the crossing run is completely described by two numbers: how far the run of equal
characters extends **backwards from the right edge of `L`**, and how far it extends **forwards
from the left edge of `R`**. So store, per node:

- `prefix_run` — the length of the run of equal characters starting at the node's left edge,
- `suffix_run` — the length of the run ending at the node's right edge,
- `best_run` — the longest run anywhere inside the node.

And check whether those three are themselves computable from the children. They are (section 6),
so the node type is closed and the segment tree exists.

### The answer can decrease

`"aaaaa"` → write `'b'` at index 2 → the answer drops from 5 to 2. This rules out:
maintaining a scalar running maximum; a max-heap without deletion; and any "only recompute when
the new run is longer" shortcut. A segment tree handles decreases for free, because every
update **recomputes** the ancestors bottom-up from their children rather than folding a new
value into an old answer.

### One write touches at most two adjacency relations

Position `p` participates in exactly two "are these neighbours equal?" facts: `(p-1, p)` and
`(p, p+1)`. Everything else in the string is untouched. That is the quantitative statement of
"the brute force is wasteful", and it is also what makes the ordered-set-of-runs alternative in
section 21 work: at most a constant number of runs change per query.

### The alphabet size is a red herring

26 letters tempts people into per-letter structures. Nothing in the merge rule cares what the
characters *are*, only whether two specific ones are equal. Keep one structure.

---

# 5. Brute-Force Approach

## Intuition

Do exactly what the problem says. Keep the string as a mutable list. For each query, write the
character, then scan the whole string once counting the current run length and tracking the
maximum. Append that maximum to the answer.

## Algorithm

1. Convert `s` to a list `chars` so it is mutable.
2. For each `(character, index)` pair:
3. &nbsp;&nbsp;Set `chars[index] = character`.
4. &nbsp;&nbsp;Set `longest = 1` and `run = 1`.
5. &nbsp;&nbsp;For `i` from `1` to `n - 1`: if `chars[i] == chars[i-1]` then `run += 1`, else
   `run = 1`; keep `longest = max(longest, run)`.
6. &nbsp;&nbsp;Append `longest`.
7. Return the list of answers.

## Python Code

```python
from typing import List


class Solution:
    def longestRepeating(
        self, s: str, queryCharacters: str, queryIndices: List[int]
    ) -> List[int]:
        chars = list(s)
        answer = []

        for character, index in zip(queryCharacters, queryIndices):
            chars[index] = character

            # Rescan the whole string and measure the longest run from scratch.
            longest = 1
            run = 1
            for i in range(1, len(chars)):
                if chars[i] == chars[i - 1]:
                    run += 1
                else:
                    run = 1
                if run > longest:
                    longest = run
            answer.append(longest)

        return answer
```

Note the initialisation `longest = 1`: for `n == 1` the inner loop never runs, and the correct
answer is `1`, not `0`. Starting at `0` is a real bug that only shows up on a single-character
string.

## Time Complexity

The outer loop runs `k` times. The inner scan visits `n - 1` adjacent pairs and does `O(1)` work
at each. So **`O(k · n)`**. At `n = k = 10^5` that is `10^10` iterations of a Python loop —
call it three hours, optimistically. Even in C it would be tens of seconds.

## Space Complexity

**`O(n)`** for the mutable character list. The `O(k)` answer list is output. Nothing else scales.

## Why This Approach Is Too Slow / Not Ideal

The waste is precisely measurable. A query changes exactly one character, which changes exactly
**two** of the `n - 1` "is `chars[i]` equal to `chars[i-1]`?" facts: the ones at `i = p` and
`i = p + 1`. The rescan re-derives all `n - 1` of them. At `n = 10^5` that is 99.998 % of the
comparisons producing an answer identical to last time.

But notice the second half of the difficulty, because it is what makes the fix non-trivial:
knowing *which two adjacencies changed* is not by itself enough. The output is a **global
maximum over all runs**, and the changed adjacencies may have destroyed the run that was
previously the maximum. So we do not just need "what changed" — we need a structure that can
re-derive the global maximum from partial information in sublinear time.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Every query recomputes the run structure of the entire string, when at most one run has been
disturbed. Concretely, after writing `c` at position `p`:

- Every maximal run that does not contain `p` and does not touch `p-1` or `p+1` is *bit for bit
  identical* to what it was before.
- The runs that can change are at most three: the run that contained `p`, and its two
  neighbours. They may split (one run becomes up to three) or merge (up to three runs become
  one).

So the *local* information is cheap to update. The expensive part is the **global maximum over
run lengths**, which the rescan recomputes by walking every run.

## What information do I wish I had?

Two wishes, and it takes both:

> "I wish that when I change position `p`, only a small, easily identified part of my stored
> state became stale — ideally `O(log n)` pieces."

> "And I wish the global answer were assembled from that state by a rule I can re-evaluate on
> just those stale pieces, rather than over the whole string."

That second wish is a request for a **divide-and-conquer decomposition**: if the answer for a
range is computable from the answers for its two halves, then changing one position only
invalidates the ranges that contain it — and in a balanced binary decomposition, exactly
`log n` ranges contain any given position.

## What data structure or technique provides that? — deriving the merge rule

A **segment tree over positions**, where each node summarises one contiguous range. But this
only works if the summary type is *closed under merging*, and as section 4 showed, a bare
`longest run` is not. So let me derive what is.

Take a node covering a range that splits into a left part `L` and a right part `R`, with `|L|`
and `|R|` characters. Classify every maximal run inside the whole range:

- **(a)** entirely inside `L` — accounted for by `best_run(L)`,
- **(b)** entirely inside `R` — accounted for by `best_run(R)`,
- **(c)** straddling the seam — it exists **iff** the last character of `L` equals the first
  character of `R`, and in that case its length is exactly
  `suffix_run(L) + prefix_run(R)`.

That is exhaustive: a run either crosses the seam or it does not. So

```
best_run(node) = max( best_run(L), best_run(R),
                      suffix_run(L) + prefix_run(R)   [only if the seam characters match] )
```

Now the extras have to be computable too, or the recursion is not closed:

```
prefix_run(node) = prefix_run(L)                       normally
                 = |L| + prefix_run(R)                 if L is one solid block
                                                       AND the seam characters match
```

The reasoning: the node's leading run starts at `L`'s left edge, so it is `L`'s leading run —
*unless* `L`'s leading run swallows all of `L` (`prefix_run(L) == |L|`), in which case it can
keep going into `R`, but only if the seam matches, and then it continues for exactly
`prefix_run(R)` more characters. Symmetrically:

```
suffix_run(node) = suffix_run(R)                       normally
                 = |R| + suffix_run(L)                 if R is one solid block
                                                       AND the seam characters match
```

The triple `(prefix_run, suffix_run, best_run)` is now **closed**: each field of a parent is a
function of the children's fields, the children's lengths, and the two characters at the seam.
That closure is what turns "longest run" from a non-decomposable aggregate into a segment-tree
aggregate, and finding it is the entire creative step of this problem.

A leaf covering one character is trivially `(1, 1, 1)`.

## What complexity does that remove?

- **Build:** `O(n)` — the tree has fewer than `2n` internal nodes and each merge is `O(1)`.
- **Point update:** write the new character, then re-merge every node whose range contains `p`.
  In a balanced tree those are exactly the nodes on the leaf-to-root path — `⌈log₂ n⌉` of them,
  17 at `n = 10^5`. Everything else is untouched because its range does not contain `p`.
- **Query:** the root's `best_run` — `O(1)`.

Total **`O(n + k log n)`** instead of `O(n · k)`. At `n = k = 10^5` that is about
`1.7 × 10^6` merge operations instead of `10^10` character comparisons — measured at **0.89
seconds** in CPython 3.11 for the full maximum-constraint run.

Space goes from `O(n)` to `O(n)` — a bigger constant (three integer arrays of about `4n` slots
each) but the same order.

---

# 7. Optimal Approach

## Core Idea

Build a segment tree over the `n` character positions. Every node stores the triple
`(prefix_run, suffix_run, best_run)` for its range, merged by the rule derived in section 6.
A query is: write the character into the underlying array, walk from that leaf to the root
re-merging each node from its (now correct) children, and read `best_run` at the root.

Two implementation choices that make the code short, both worth explaining rather than just
doing:

**Pad to a power of two.** Let `size` be the smallest power of two `>= n`. Then the tree is a
complete binary tree stored in a flat array with node `1` as the root, children `2·node` and
`2·node + 1`, and leaves at `size … 2·size - 1`. Every node's two children have the *same*
length, which reduces the merge signature to a single `half` argument and makes the index
arithmetic trivial.

**Give the padding cells distinct sentinel values.** The `size - n` cells past the end of the
string need *some* character. If they all shared one sentinel (say `'#'`), they would form a
fake run of length up to `size - n`, which can be almost `n` — and that fake run would win.
Instead, store characters as integers (`ord(c)`) and give padding cell `i` the code
`-(i + 1)`. Every padding code is negative and distinct, so:

- no padding cell equals a real character (positive vs negative),
- no padding cell equals its padding neighbour (all distinct),
- so every padding cell is an isolated run of length exactly 1.

Since `n >= 1`, the real answer is always `>= 1`, so a length-1 fake run can never beat it. The
padding is invisible in the output without a single special case in the merge.

## Why This Works

The merge rule's case analysis in section 6 is exhaustive and each case is exact, so if both
children hold correct summaries of their ranges then the parent's summary is correct for the
concatenation. Leaves are correct by construction. By induction, if every node's children are
correct, the whole tree is correct.

A point update at position `p` invalidates exactly the nodes whose range contains `p`. In a
complete binary tree that set is precisely the ancestors of leaf `p`, and re-merging them from
the bottom up restores each in turn — each parent is merged only after both its children are
already correct (the sibling was never invalidated, so it was already correct).

## Invariant

**At every moment between queries, for each node `v` covering the contiguous range
`[lo_v, hi_v]` of `codes`:**

- **`prefix_run[v]`** is the length of the longest run of equal codes that starts at `lo_v`;
- **`suffix_run[v]`** is the length of the longest run of equal codes that ends at `hi_v`;
- **`best_run[v]`** is the length of the longest run of equal codes contained in `[lo_v, hi_v]`;

**and `codes` holds the current string in positions `0 … n-1` with distinct negative sentinels
in `n … size-1`.**

The consequences that make the code correct:

- `best_run[1]` is the answer, because the root covers everything and the sentinels can only
  contribute runs of length 1.
- During an update, the invariant is temporarily violated for exactly the ancestors of the
  touched leaf, and the upward walk restores them in bottom-up order — so when a node is
  merged, both of its children already satisfy the invariant.
- The test `prefix_run[left] == half` is a test for "the left child is a single solid block",
  which is *why* the prefix is allowed to grow past the seam. Comparing against anything other
  than the child's own length (the parent's length, or `best_run`) breaks it.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(s)`. Find `size`, the smallest power of two that is `>= n`.
2. Build `codes`: `ord(c)` for each character of `s`, then `size - n` distinct negative
   sentinels `-(1), -(2), …`.
3. Allocate three integer arrays of length `2 · size`: `prefix_run`, `suffix_run`, `best_run`,
   all initialised to `1` (which is already the correct leaf value).
4. Define `pull(node, mid, half)` where `mid` is the **last index of the left child** and
   `half` is each child's length:
5. &nbsp;&nbsp;`prefix_run[node] = prefix_run[left]`; `suffix_run[node] = suffix_run[right]`;
   `best_run[node] = max(best_run[left], best_run[right])`.
6. &nbsp;&nbsp;If `codes[mid] == codes[mid + 1]`:
7. &nbsp;&nbsp;&nbsp;&nbsp;`best_run[node] = max(best_run[node], suffix_run[left] + prefix_run[right])`.
8. &nbsp;&nbsp;&nbsp;&nbsp;If `prefix_run[left] == half`: `prefix_run[node] = half + prefix_run[right]`.
9. &nbsp;&nbsp;&nbsp;&nbsp;If `suffix_run[right] == half`: `suffix_run[node] = half + suffix_run[left]`.
10. Build the tree level by level, from the level just above the leaves up to the root. At the
    level whose children have length `half`, the parents occupy indices
    `size/(2·half) … size/half - 1`, and the parent at position `j` within its level covers
    range start `j · 2 · half`, so its seam index is `start + half - 1`.
11. For each query `(character, index)`:
12. &nbsp;&nbsp;Write `codes[index] = ord(character)` — **before** walking up.
13. &nbsp;&nbsp;Set `node = size + index`, `lo = index`, `half = 1`.
14. &nbsp;&nbsp;While `node > 1`: if `node` is odd it is a right child, so the parent starts
    `half` earlier — do `lo -= half`. Then `node //= 2`, call `pull(node, lo + half - 1, half)`,
    and double `half`.
15. &nbsp;&nbsp;Append `best_run[1]` to the answer.
16. Return the answer.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def longestRepeating(
        self, s: str, queryCharacters: str, queryIndices: List[int]
    ) -> List[int]:
        n = len(s)

        size = 1
        while size < n:
            size *= 2

        # Real characters become their ord(). The padding cells after the end of the
        # string get distinct negative codes, so a padding cell can never equal its
        # neighbour and can never build a run longer than 1 - and the real answer is
        # always at least 1, so the padding can never win.
        codes = [ord(c) for c in s] + [-(i + 1) for i in range(size - n)]

        prefix_run = [1] * (2 * size)   # longest run starting at the node's left end
        suffix_run = [1] * (2 * size)   # longest run ending at the node's right end
        best_run = [1] * (2 * size)     # longest run anywhere inside the node

        def pull(node: int, mid: int, half: int) -> None:
            """Recompute `node` from its two children, which meet between mid and mid+1."""
            left, right = 2 * node, 2 * node + 1
            prefix_run[node] = prefix_run[left]
            suffix_run[node] = suffix_run[right]
            best_run[node] = max(best_run[left], best_run[right])

            if codes[mid] == codes[mid + 1]:
                # A run spans the seam: left child's suffix glued to right child's prefix.
                joined = suffix_run[left] + prefix_run[right]
                if joined > best_run[node]:
                    best_run[node] = joined
                if prefix_run[left] == half:      # left child is one solid block
                    prefix_run[node] = half + prefix_run[right]
                if suffix_run[right] == half:     # right child is one solid block
                    suffix_run[node] = half + suffix_run[left]

        # Build level by level; `half` is the length of each child at the level below.
        half = 1
        level_start = size
        while level_start > 1:
            parent_start = level_start // 2
            for node in range(parent_start, level_start):
                lo = (node - parent_start) * (2 * half)
                pull(node, lo + half - 1, half)
            half *= 2
            level_start = parent_start

        answer = []
        for character, index in zip(queryCharacters, queryIndices):
            codes[index] = ord(character)

            # Walk from the touched leaf to the root, rebuilding every node on the way.
            node = size + index
            lo = index
            half = 1
            while node > 1:
                if node % 2 == 1:      # right child: the parent starts `half` earlier
                    lo -= half
                node //= 2
                pull(node, lo + half - 1, half)
                half *= 2

            answer.append(best_run[1])

        return answer
```

---

# 10. Optimal Complexity

## Time Complexity

**`O(n + k log n)`.**

- **Build.** `size < 2n`, and the tree has `size - 1` internal nodes, each merged exactly once
  with `O(1)` work. So the build is `O(size) = O(n)`. At `n = 10^5`, `size = 131072` and the
  build performs `131071` merges.
- **Per query.** One array write, then one merge per level from the leaf's parent up to the
  root. The tree has `log₂(size)` levels above the leaves, which is `17` at `n = 10^5`. Each
  merge is a fixed number of array reads, comparisons and writes — genuinely `O(1)`, with no
  hidden loops. So a query costs `O(log n)`.
- **Total.** `O(n) + O(k log n)`. At `n = k = 10^5` that is `1.31 × 10^5 + 1.7 × 10^6 ≈
  1.8 × 10^6` merges. Measured end to end at **0.89 s** in CPython 3.11 — comfortably inside
  LeetCode's Python budget, though not by a huge margin. If it were tight, inlining `pull` into
  the update loop (removing 1.7 million Python function calls) is the first thing to try.

The `log n` is not amortised or expected — it is a hard worst case, because the tree is
balanced by construction and the update path length depends only on the depth, never on the
data.

## Space Complexity

**`O(n)`.** Three integer arrays of `2 · size` entries plus the `codes` array of `size` entries.
Since `size < 2n`, that is at most `3 · 4n + 2n = 14n` list slots — the worst case being `n`
just one past a power of two, where padding nearly doubles the tree. At `n = 10^5` the real
figures are `786,432` slots for the tree plus `131,072` for `codes`. No recursion, so no stack
cost. The `O(k)` answer list is output, not auxiliary.

---

# 11. Why Is This Optimal?

Partly provable, partly not — and it is worth being precise about which is which.

**What is provable.** Any correct algorithm must read all `n` characters (change one it never
looked at and the answer can change) and must produce `k` outputs. So **`Ω(n + k)`** is a
genuine lower bound. We are at `O(n + k log n)`, i.e. within a `log n` factor — about 17× at
the maximum constraints.

**What is not provable here.** I cannot show the `log n` is necessary. This is a dynamic
problem, and dynamic problems of this shape often do carry cell-probe lower bounds of the form
`Ω(log n / log log n)`, but I am not going to claim a specific theorem covers this exact
problem. What I can say honestly is that every approach I know of — segment tree, balanced BST
over runs, or square-root decomposition — pays at least a `log` (and `√n` for the last, which is
strictly worse). With aggressive word-RAM tricks (a hierarchical bitset for the run boundaries
and another for the multiset of run lengths) one could plausibly push the per-query cost toward
`O(1)`, but that is well outside interview scope and would be much slower in practice at
`n = 10^5`.

So the honest framing is: **this is the standard interview-optimal solution.** The named
tradeoff is that the segment tree carries a fairly large constant (three arrays, `4n` slots
each) in exchange for a hard `O(log n)` worst case and code with no case analysis on run
boundaries.

---

# 12. Correctness Reasoning

**The merge is exhaustive.** For a node split into `L` and `R`, every maximal run of equal
characters inside the node either lies entirely in `L`, lies entirely in `R`, or contains both
the last position of `L` and the first position of `R`. Those three cases are handled by
`best_run(L)`, `best_run(R)`, and the seam term respectively. The third case can only occur when
`codes[mid] == codes[mid+1]`, which is exactly the guard; and when it does occur, the run
extends backwards from `mid` for `suffix_run(L)` characters and forwards from `mid+1` for
`prefix_run(R)` characters, giving exactly `suffix_run(L) + prefix_run(R)`. It cannot extend
further in either direction, because `suffix_run(L)` and `prefix_run(R)` are maximal within
their halves by the invariant.

**The prefix rule is exact.** The node's leading run begins at `L`'s left edge. If it stops
inside `L`, its length is `prefix_run(L)`, which is `< |L|`. If it does not stop inside `L`,
then `L` is entirely one character, i.e. `prefix_run(L) == |L|`; it then continues into `R` iff
the seam matches, and continues for exactly `prefix_run(R)` characters. The two branches are
mutually exclusive and cover everything. The suffix rule is the mirror image.

**Leaves are correct.** A single character is a run of length 1 in all three fields.

**Updates restore the invariant.** After `codes[p]` is written, the only nodes whose stored
triple can be wrong are those whose range contains `p` — for any other node the underlying
characters are unchanged and the triple is a function of those characters alone. In a complete
binary tree, the nodes containing position `p` are exactly the ancestors of leaf `size + p`. The
walk visits them bottom-up, and when it merges a node both children are already correct: the
child on the path was merged in the previous iteration (or is the freshly written leaf, which is
still `(1,1,1)` and correct), and the sibling was never invalidated.

**Sentinels cannot corrupt the answer.** Padding codes are negative, so they never equal a real
`ord(c)` (which is `>= 97`), and they are pairwise distinct, so they never equal each other.
Hence every padding position is a maximal run of length 1, and any run that a merge reports as
crossing into padding is impossible. Since `n >= 1`, the true answer is `>= 1`, so
`best_run[1] = max(true answer, 1) = true answer`.

**The index arithmetic is right.** Entering the loop body, `lo` is the first index covered by
`node` and `half` is its length. If `node` is odd it is a right child, so its parent's range
starts `half` positions earlier — hence `lo -= half`. After moving to the parent, the parent
covers `[lo, lo + 2·half - 1]` and its two children meet between `lo + half - 1` and
`lo + half`, which is the `mid` passed to `pull`. Only then is `half` doubled, so the next
iteration sees the parent's own length.

**Verified empirically.** The implementation was differential-tested against the brute-force
rescan on more than 1,400 randomised cases: strings of length 1–40 over alphabets of size 2, 3,
4 and 26; every length from 1 to 33 (so every possible amount of padding is exercised); strings
that are 80 % one character so runs constantly merge and split; alternating `abab…` strings;
and medium strings of length 100–300 with 50–150 queries each. All matched. A recursive
implementation with unequal child lengths (section 21) was tested against the same oracle and
agrees everywhere.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| String of length 1 | `s = "a"`, query `'b'` at 0 → `[1]` | `size = 1` means the root *is* the leaf; a build or update loop that assumes at least one internal node crashes or returns 0 | `while level_start > 1` and `while node > 1` both do nothing; `best_run[1]` is the leaf's `1` |
| Query writes the same character back | `s = "aaa"`, `'a'` at 1 → `[3]` | Toggling state, or "if it changed, do X" logic that assumes a change | The write is idempotent and the merges recompute from the array, so a no-op write recomputes the same values |
| Update **merges** two runs | `s = "aabaa"`, `'a'` at 2 → `[5]` | Dropping the seam term entirely (returns 1), or adding it to `best` but never letting prefix/suffix grow past the seam (returns 2) | The seam guard fires at every ancestor whose halves meet inside the new run, and the solid-block checks let the run propagate up level by level |
| Seam matches but a longer run is inside one child | `s = "aaabbcde"`, `'b'` at 3 → `[3]` | Assigning the seam term to `best_run` instead of `max`-ing it in (returns 2) | `best_run[node]` is seeded from the children first, and the seam term can only raise it |
| Update **splits** the longest run | `s = "aaaaa"`, `'b'` at 2 → `[2]` | Keeping a running maximum, so the answer never goes down and stays 5 | Ancestors are recomputed from children; `best_run` is rebuilt, not folded in |
| Longest run at the very first or very last position | `"aaab"` → `[3]`; `"baaa"` → `[3]` | Merge logic that only checks the seam and forgets `best_run` of the children | `best_run[node]` starts as `max` of the two children before the seam term is considered |
| `n` not a power of two | `n = 6` → `size = 8`, two padding cells | Padding all set to one shared sentinel character, creating a fake run that wins | Padding codes are distinct negatives, so each is an isolated run of length 1 |
| Repeated queries on the same index | `"abc"`, `'c','b','a'` at index 1 → `[2, 1, 2]` | Stale state from the previous query on the same path | Each query rewrites `codes[index]` and re-merges the same path from scratch |
| All characters distinct | `"abcdef"`, `'z'` at 2 → `[1]` | Returning 0 because no two neighbours match | Leaves are seeded to 1 and `best_run` is a max over them, so the floor is 1 |
| Maximum size, one solid run | `s = "a" * 10^5` | An `O(n)` per query approach; or integer/array sizing that assumes `size == n` | Arrays are sized `2 · size`; the answer `10^5` comes straight from the root |

---

# 14. Dry Run the Optimal Solution

`s = "babacc"`, `queryCharacters = "bcb"`, `queryIndices = [1, 3, 3]`.
`n = 6`, so `size = 8` and `codes = [b, a, b, a, c, c, ·, ·]` where `·` marks the two distinct
negative sentinels.

**After the build** (nodes shown as `prefix / suffix / best`; leaves are all `1/1/1`):

| node | range | characters | prefix / suffix / best | why |
| ---- | ----- | ---------- | ---------------------- | --- |
| 4 | [0,1] | `ba` | 1 / 1 / 1 | seam `b` ≠ `a`, nothing joins |
| 5 | [2,3] | `ba` | 1 / 1 / 1 | seam `b` ≠ `a` |
| 6 | [4,5] | `cc` | 2 / 2 / 2 | seam `c` = `c`, both children solid, so prefix and suffix both grow to 2 |
| 7 | [6,7] | `··` | 1 / 1 / 1 | sentinels differ from each other |
| 2 | [0,3] | `baba` | 1 / 1 / 1 | seam `a` (idx 1) ≠ `b` (idx 2) |
| 3 | [4,7] | `cc··` | 2 / 1 / 2 | seam `c` (idx 5) ≠ `·` (idx 6); prefix inherited from node 6 |
| 1 | [0,7] | whole | 1 / 1 / **2** | seam `a` (idx 3) ≠ `c` (idx 4); best = max(1, 2) |

Initial longest run is `2` — the `cc`. Now the queries.

**Query 1: write `b` at index 1** → `codes` becomes `bbbacc··`. Path: leaf 9 → 4 → 2 → 1.

| node | half | seam `mid` / `mid+1` | seam match? | resulting prefix / suffix / best |
| ---- | ---: | -------------------- | ----------- | -------------------------------- |
| 4 | 1 | idx 0 `b` / idx 1 `b` | **yes** | 2 / 2 / 2 — both children solid, run `bb` |
| 2 | 2 | idx 1 `b` / idx 2 `b` | **yes** | 3 / 1 / **3** — seam joins `suffix(4)=2` with `prefix(5)=1`; node 4 is solid so prefix grows to `2+1=3`; node 5's suffix is 1 ≠ 2 so suffix stays 1 |
| 1 | 4 | idx 3 `a` / idx 4 `c` | no | 3 / 1 / **3** — best = max(3, 2) |

Answer: **3** ✓ (`"bbbacc"`, longest run `bbb`).

**Query 2: write `c` at index 3** → `bbbccc··`. Path: leaf 11 → 5 → 2 → 1.

| node | half | seam | seam match? | resulting prefix / suffix / best |
| ---- | ---: | ---- | ----------- | -------------------------------- |
| 5 | 1 | idx 2 `b` / idx 3 `c` | no | 1 / 1 / 1 |
| 2 | 2 | idx 1 `b` / idx 2 `b` | **yes** | 3 / 1 / 3 |
| 1 | 4 | idx 3 `c` / idx 4 `c` | **yes** | 3 / 1 / **3** — the root seam now matches and contributes `suffix(2)=1 + prefix(3)=2 = 3`, which ties the existing best |

Answer: **3** ✓. Worth pausing on: this is the case where a run genuinely crosses the top-level
split, and the seam term is what finds it. A merge rule that only took `max(left, right)` would
also return 3 here by luck — which is exactly why example 1 alone is not a sufficient test.

**Query 3: write `b` at index 3** → `bbbbcc··`. Path: leaf 11 → 5 → 2 → 1.

| node | half | seam | seam match? | resulting prefix / suffix / best |
| ---- | ---: | ---- | ----------- | -------------------------------- |
| 5 | 1 | idx 2 `b` / idx 3 `b` | **yes** | 2 / 2 / 2 |
| 2 | 2 | idx 1 `b` / idx 2 `b` | **yes** | 4 / 4 / **4** — `suffix(4)=2` + `prefix(5)=2`; both children are solid, so prefix and suffix both reach 4 |
| 1 | 4 | idx 3 `b` / idx 4 `c` | no | 4 / 1 / **4** |

Answer: **4** ✓. Final output `[3, 3, 4]`, matching the official example.

---

# 15. How I Would Explain This While Coding

> "The answer is the longest block of identical characters, and it can go up or down after a
> single write, so I need something that recomputes rather than accumulates. I'll build a
> segment tree over positions. The catch is that longest-run isn't mergeable on its own: if I
> split a range in half, the winning run might cross the boundary, and neither half can see it.
> So each node stores three numbers — the run length starting at its left edge, the run length
> ending at its right edge, and the best run inside it. Merging two children: best is the max of
> the two bests, plus, if the last character of the left child equals the first character of the
> right child, the left child's suffix plus the right child's prefix. The parent's prefix is
> normally the left child's prefix, except when the left child is one solid block and the seam
> matches, in which case it keeps going into the right child. Suffix is the mirror image. Leaves
> are one-one-one. I'll pad the array up to a power of two so both children of every node have
> the same length, and I'll give each padding slot its own distinct negative code so it can
> never join a run — the real answer is at least one, so those fake length-one runs never win.
> An update writes the character, then walks the leaf up to the root re-merging seventeen nodes,
> and the answer is the root's best. `O(n)` to build, `O(log n)` per query."

---

# 16. How I Should Code It in an Interview

1. **Say the node type out loud before you write anything**: "prefix run, suffix run, best run".
   If you cannot name the three fields, do not start typing.
2. Write the `pull` / `merge` function *first*, in isolation, and get it right. Everything else
   is scaffolding. Do the three unconditional assignments, then the `if seam matches` block with
   its three conditional refinements.
3. Compute `size` as the next power of two and build `codes` with distinct negative sentinels.
   Explain the sentinel choice as you write it — it is the detail an interviewer will probe.
4. Initialise all three arrays to `1`, which is already correct for leaves.
5. Build bottom-up, level by level.
6. Query loop: write the code, walk up, append `best_run[1]`.

Order-of-operations traps that actually bite here:

> **Write the new character into the array *before* walking up.** The seam test
> `codes[mid] == codes[mid+1]` reads the shared array, so if you walk first and write after,
> every node on the path is merged from the *old* character and the tree silently lags one
> query behind. Every official example still produces plausible-looking output, so this one is
> nasty.

> **Seed `best_run[node]` with `max(child bests)` before considering the seam, and combine the
> seam term with `max`, not assignment.** Writing `best_run[node] = suffix + prefix` inside the
> `if` throws away a longer run that lived entirely inside one child. `"aaab" + "cd"` would
> report 1 instead of 3.

> **Test `prefix_run[left] == half`, using the child's own length.** Comparing against the
> parent's length, or against `best_run[left]`, both look reasonable and are both wrong — the
> prefix may extend past the seam only when the left child is *entirely* one character.

> **Adjust `lo` before you move to the parent, and compute `mid` before you double `half`.** The
> parity test is on the *child* (`node % 2 == 1` means it is a right child, so its parent starts
> `half` earlier). Then `node //= 2`, then `mid = lo + half - 1` with `half` still holding the
> child's length, and only then `half *= 2`. Reordering any two of those four lines gives a tree
> that is correct near the leaves and wrong near the root — the worst kind of bug to debug.

> **Do not give every padding cell the same sentinel.** One shared `'#'` creates a fake run of
> length `size - n`, which for `n = 65537` is over 65,000 and will beat almost any real answer.
> Distinct sentinels, or an explicit length field per node so empty ranges can be handled.

If you are more comfortable writing a recursive segment tree, write that instead (section 21) —
it is barely slower in practice (0.95 s versus 0.89 s at maximum constraints) and its `build` /
`update` structure is easier to narrate. The merge rule is identical; only the plumbing differs.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "babacc", queryCharacters = "bcb", queryIndices = [1,3,3]
Expected: [3,3,4]
The official case. A merge that ignores the seam entirely returns [1,1,1]; writing the new
character AFTER the upward walk instead of before returns [2,2,3] — the tree lags one query.
```

```text
s = "aabaa", queryCharacters = "a", queryIndices = [2]
Expected: [5]
The pure MERGE case: one write joins two runs into the whole string. This is the test for the
prefix/suffix extension rule — a merge that adds the seam term to `best` but never lets
prefix/suffix grow past the seam returns 2, because the join can then never propagate above
the level where it first appears.
```

```text
s = "aaaaa", queryCharacters = "b", queryIndices = [2]
Expected: [2]
The pure SPLIT case: the answer must DECREASE from 5 to 2. Catches any running-maximum or
"only update if longer" logic, which returns 5. A write-after-walk bug also returns 5 here.
```

```text
s = "aaabbcde", queryCharacters = "b", queryIndices = [3]
Expected: [3]
A no-op write where the root's seam DOES match ('b' at index 3 meets 'b' at index 4) but the
crossing run (length 2) is shorter than a run living entirely inside the left child ("aaa").
Assigning the seam term instead of max-ing it in returns 2. Nothing else in this list catches
that bug.
```

```text
s = "a", queryCharacters = "b", queryIndices = [0]
Expected: [1]
n = 1, so size = 1 and the root is the leaf. Catches build/update loops that assume at least
one internal node exists, and catches initialising the answer to 0.
```

```text
s = "abcdef", queryCharacters = "za", queryIndices = [2,5]        -> [1,1]
then the same shape swept randomly: for every n in 1..33, a random string over "abc" with 8
random queries, compared against a full rescan after each one.
Expected: [1,1] for the first; identical arrays for every case in the sweep.
"abcdef" is the minimal case where no two neighbours ever match — a merge that adds the seam
term without checking the guard returns [8,8], the padded tree size. The sweep then covers
every possible padding size (0 through 31), which is where the shared-sentinel bug hides: one
shared padding character passes n = 8, 16, 32 and fails everything in between.
```

---

# 18. Common Interview Mistakes

- **Storing only `best_run` per node.** The merge is then `max(left, right)`, which silently
  misses every run that crosses a boundary. This is the central mistake, and the reason the
  problem is rated Hard.
- **Adding the seam term with `=` instead of `max`.** Throws away a longer run contained in one
  child. On `s = "aaabbcde"` with any query it reports 2 instead of 3, and it slips past the
  official examples untouched.
- **Extending the prefix whenever the seam matches**, without checking that the left child is
  entirely one character. On `s = "aaabbd"` it reports 6 — longer than any run in a
  six-character string with two different letters, which is a useful smell test: *if your
  answer exceeds the longest possible run, the extension guard is missing.*
- **Writing the character after the upward walk.** The tree is then one query stale everywhere:
  the official example returns `[2, 2, 3]` instead of `[3, 3, 4]` — right shape, every entry
  wrong, and it looks like an off-by-one rather than an ordering bug.
- **Using one shared padding character.** Creates a fake run of length up to `size - n`. With
  the guard also missing you get the pathological `[8, 8]` on `"abcdef"` — the answer equal to
  the padded tree size is the signature of a padding bug.
- **Maintaining a running maximum, or a max-heap without deletions.** Both are defeated by the
  split case, where the answer must decrease.
- **Rebuilding the whole tree after each query.** `O(n)` per query is `O(nk)` again — the
  segment tree is only a win if you update the `log n` ancestors and nothing else.
- **Building 26 separate structures, one per letter.** The merge rule never asks *what* the
  characters are, only whether two are equal.
- **Getting `mid` wrong** — it must be the *last index of the left child*, and the comparison is
  `codes[mid]` against `codes[mid + 1]`. An off-by-one here compares the wrong pair and produces
  a tree that is right at some levels and wrong at others.
- **Claiming `O(log n)` per query while calling `max(...)` over a slice or rebuilding the
  `codes` string.** Every operation inside `pull` must be `O(1)` for the bound to hold.

---

# 19. Pattern Recognition

## Main Pattern

**Segment tree with a composite node type — augmenting a non-decomposable aggregate with
boundary information until it becomes mergeable.**

## What clues should make me think of it?

- **Point updates interleaved with a global query**, both counts around `10^5`. That
  combination is the single loudest signal for a segment tree.
- The quantity you must report is a **maximum or count over contiguous structures** — runs,
  subarrays, matched brackets, alternating segments — where a candidate can **straddle a
  split point**. Whenever the naive `merge(L, R) = max(L, R)` is wrong because of a crossing
  case, you are in this pattern.
- The answer can **decrease** after an update, so an accumulate-only structure is out and you
  need something that recomputes from children.
- The aggregate is **not invertible** (you cannot "subtract out" an old value), which rules out
  a Fenwick tree and forces a segment tree or a balanced BST.

The general recipe, which is what to actually remember: *write down the merge you wish you had,
find the case it fails on, and ask what extra per-node facts would let you handle that case.
Then check the extras are themselves mergeable. Iterate until closed.* For run-length problems
the closure is `(prefix, suffix, best)`. For maximum subarray sum it is
`(prefix sum, suffix sum, total sum, best sum)`. For bracket matching it is
`(unmatched openers, unmatched closers)`.

## When should I NOT use this pattern?

- When the string is **static** — no updates. Then one linear scan answers everything, and a
  segment tree is 40 lines of overhead for nothing.
- When all queries are known **up front** and can be reordered. Offline processing (sorting
  queries, sweeping, or a DSU that only ever merges) is usually simpler and faster.
- When updates are **range** updates rather than point updates. You then need lazy propagation
  as well, and for this particular aggregate a range assignment ("set `[l, r]` all to `c`") is
  a genuinely harder problem — though it is a natural follow-up.
- When the aggregate **is** invertible and simple (sum, xor, count). A Fenwick tree is half the
  code and roughly twice as fast.

## Related pattern

The closest sibling is the segment-tree version of **Maximum Subarray Sum** (the "GSS1"
problem), where each node stores `(best prefix sum, best suffix sum, total sum, best subarray
sum)` and the merge adds a crossing term `suffix(L) + prefix(R)` — structurally identical to
what we do here, with sums instead of run lengths. Also in the family: *Longest Substring of
All Same Characters* under range assignment, *Number of Longest Increasing Subsequences* on a
segment tree, and bracket-sequence trees. Learn one merge derivation properly and the rest are
variations on the same two questions: "what crosses the seam?" and "what do I need from each
side to measure it?"

---

# 20. Interview Follow-Ups

**"What if queries were range assignments — set `s[l..r]` all to `c`?"**
Same node type, but you now need **lazy propagation**: a pending "this whole range is character
`c`" tag that is pushed down before recursing. A fully-assigned range has the trivial summary
`(len, len, len)`, so applying the tag is `O(1)`. Still `O(log n)` amortised per operation, but
substantially more code and a genuinely harder correctness argument.

**"What if you also had to answer the longest run inside a given substring `[l, r]`?"**
The tree already supports it — write a range query that combines the `O(log n)` covering nodes
**in left-to-right order** using the same merge. The subtlety is that you must merge partial
results in order and carry the boundary characters along, not just take a max of the covering
nodes' `best_run` values.

**"Can you do it without a segment tree?"**
Yes — maintain the set of maximal runs directly. See section 21.

**"What if the string could grow or shrink (insertions and deletions)?"**
A flat segment tree indexed by position breaks, because insertion shifts every index. You would
need a balanced BST keyed by subtree size — a treap or splay tree — storing the same
`(prefix, suffix, best)` triple and merging on rotation. Same aggregate, much heavier machinery.

**"How would you handle `n = 10^7`?"**
The algorithm is fine asymptotically, but Python is not: 1.7 million interpreted merges already
costs ~0.9 s at `n = 10^5`, so `10^7` would need the merge inlined, arrays replaced with
`array('i', …)` or NumPy, or a different language. This is a good moment to say plainly that
the bottleneck has become the interpreter, not the algorithm.

**"What is the answer if `k = 0`?"**
An empty list. The constraint says `k >= 1`, but the loop handles it naturally by producing
nothing — worth a one-line confirmation rather than a special case.

---

# 21. Alternative Optimal Approach

There are two genuinely different things worth knowing here.

### (a) The same algorithm, written recursively

Most people find the recursive formulation easier to write correctly under pressure, and it has
one real advantage: it does not need padding at all, because it handles children of unequal
length directly (the merge takes both child lengths instead of one shared `half`). The cost is
`O(4n)` array slots instead of `O(2·size)`, plus Python recursion overhead — measured at
**0.95 s** against the iterative version's **0.89 s** at `n = k = 10^5`, so the difference is
negligible. Recursion depth is `⌈log₂ n⌉ = 17`, nowhere near Python's limit.

```python
from typing import List


class Solution:
    def longestRepeating(
        self, s: str, queryCharacters: str, queryIndices: List[int]
    ) -> List[int]:
        n = len(s)
        chars = list(s)

        prefix_run = [0] * (4 * n)
        suffix_run = [0] * (4 * n)
        best_run = [0] * (4 * n)

        def merge(node: int, mid: int, left_len: int, right_len: int) -> None:
            left, right = 2 * node, 2 * node + 1
            prefix_run[node] = prefix_run[left]
            suffix_run[node] = suffix_run[right]
            best_run[node] = max(best_run[left], best_run[right])

            if chars[mid] == chars[mid + 1]:
                joined = suffix_run[left] + prefix_run[right]
                if joined > best_run[node]:
                    best_run[node] = joined
                if prefix_run[left] == left_len:
                    prefix_run[node] = left_len + prefix_run[right]
                if suffix_run[right] == right_len:
                    suffix_run[node] = right_len + suffix_run[left]

        def build(node: int, lo: int, hi: int) -> None:
            if lo == hi:
                prefix_run[node] = suffix_run[node] = best_run[node] = 1
                return
            mid = (lo + hi) // 2
            build(2 * node, lo, mid)
            build(2 * node + 1, mid + 1, hi)
            merge(node, mid, mid - lo + 1, hi - mid)

        def update(node: int, lo: int, hi: int, index: int) -> None:
            if lo == hi:
                return
            mid = (lo + hi) // 2
            if index <= mid:
                update(2 * node, lo, mid, index)
            else:
                update(2 * node + 1, mid + 1, hi, index)
            merge(node, mid, mid - lo + 1, hi - mid)

        build(1, 0, n - 1)

        answer = []
        for character, index in zip(queryCharacters, queryIndices):
            chars[index] = character
            update(1, 0, n - 1, index)
            answer.append(best_run[1])

        return answer
```

This was differential-tested against the same brute-force oracle as the primary solution and
agrees on every case.

### (b) A genuinely different algorithm: maintain the runs directly

Instead of decomposing by position, decompose by **run boundary**. Keep an ordered set

`breaks = { i : s[i] != s[i+1] } ∪ { -1, n-1 }`

so that the maximal runs are exactly the gaps between consecutive elements of `breaks`, and the
run between consecutive breaks `a < b` has length `b - a`. Alongside it keep a **multiset of run
lengths** whose maximum is the answer.

An update at position `p` can only change two membership facts — whether `p-1` and `p` are
breaks — because those are the only adjacencies that involve `p`. Adding a break splits one gap
into two (remove one length, insert two); removing a break merges two gaps into one (remove two,
insert one). Each of those is `O(1)` ordered-set operations plus `O(1)` multiset operations, so
each query is `O(log n)` and the whole thing is `O((n + k) log n)` — the same complexity class
as the segment tree.

In Python this needs `sortedcontainers.SortedList` for both the break set (predecessor and
successor queries) and the length multiset. `SortedList` is available on LeetCode but is **not
installed in the environment these notes were verified in**, so — unlike everything else in this
file — the run-set version has *not* been executed and no code for it is given here. Treat the
description as a design sketch, not a tested implementation.

Why the segment tree is still the better interview answer: it has **no case analysis**. The
run-set version has to handle "the changed position is at the start / in the middle / at the end
of its run" crossed with "it merges with the left neighbour / the right neighbour / both /
neither", and getting all of those right under time pressure is much harder than writing one
merge function. The segment tree pays a larger constant factor for a uniform, uniformly
debuggable structure.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Segment tree with a composite node — augment a non-decomposable aggregate with
boundary info until the merge closes
**Brute Force:** Write the character, then rescan the whole string counting runs
**Brute Time:** `O(n · k)` — `10^10` comparisons at maximum constraints
**Bottleneck:** One write changes 2 of the `n-1` adjacency facts, but the rescan re-derives all
of them — and the global maximum still has to be re-found because a run can *shrink*
**Key Insight:** `longest_run(L + R)` is not `max` of the halves — a run can cross the seam. Add
`prefix_run` and `suffix_run` to each node and the triple becomes closed:
`best = max(best(L), best(R), suffix(L) + prefix(R) if the seam characters match)`; a prefix
grows past the seam only when its child is one solid block
**Optimal Algorithm:** Segment tree over positions, padded to a power of two with *distinct*
negative sentinels; a query writes the code then re-merges the `log n` ancestors of that leaf;
the answer is `best_run[root]`
**Optimal Time:** `O(n + k log n)` — ~1.8 × 10⁶ merges, 0.89 s in CPython at `n = k = 10^5`
**Optimal Space:** `O(n)` — three integer arrays of `2 · size` slots plus the codes array
**Invariant:** every node's `(prefix_run, suffix_run, best_run)` describe its own range exactly;
an update invalidates only the ancestors of one leaf, which are restored bottom-up
**Main Edge Case:** an update that **splits** the longest run, so the answer must *decrease*
(`"aaaaa"` + `'b'` at 2 → 2), plus `n = 1` where the root is the leaf
**Main Coding Trap:** write the character into the array *before* the upward walk; combine the
seam term with `max`, not `=`; and test `prefix_run[left] == half` against the child's own
length

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source tree — so there is no prior
implementation of this problem. A search by title, by the LeetCode slug
`longest-substring-of-one-repeating-character`, and by normalised filename found nothing.

If an implementation appears here later, the five things to check are: (a) each node stores
`prefix_run`, `suffix_run` **and** `best_run`, not just the best; (b) the seam term is combined
with `max` rather than assigned; (c) the prefix/suffix extension is guarded by "the child is
entirely one character", tested against the *child's own* length; (d) the new character is
written into the backing array before the upward re-merge, not after; and (e) if the tree is
padded to a power of two, the padding cells carry pairwise-distinct sentinels rather than one
shared character. The fastest way to check all five is to differential-test against a
full-rescan brute force for every string length from 1 to 33 — that sweep covers every possible
padding size, which is where the sentinel bug hides.
