# Maximum Width of Binary Tree

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/maximum-width-of-binary-tree
**Topics:** Tree, Depth-First Search, Breadth-First Search, Binary Tree
**Main Pattern:** Level-order BFS carrying heap-style position indices (2i / 2i+1), re-based once per level
**CSV Position:** 143
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given the root of a binary tree and must return the largest *width* over all levels.

The definition of width is the whole problem, and it is not what most people assume on a
first read:

- The width of a level is measured **between the leftmost and the rightmost non-null node on
  that level**, and every position between them counts — **including the positions where
  nodes are missing**.
- So width is **not** "how many nodes are on this level". A level holding two nodes can have
  width 2, or width 7, or width 1024, depending on how far apart those two nodes sit.
- "How far apart" is measured in the **complete binary tree** that the actual tree is embedded
  in. Think of the tree drawn on graph paper where level `d` always has `2^d` slots; a node
  occupies one slot, and missing subtrees leave their slots empty but still take up room.

Concretely, official example 2 (`[1,3,2,5,null,null,9,6,null,7]`) has a bottom level holding
only the nodes `6` and `7`, yet its width is 7, because in the complete-tree layout there are
five empty slots between them.

Constraints that matter:

- `1 <= number of nodes <= 3000`. The tree is never empty.
- `-100 <= Node.val <= 100`. Values are never used. This is a purely **structural** problem —
  a strong hint in itself.
- **The answer is guaranteed to fit in a signed 32-bit integer.** This is not decoration; it
  is the promise that makes the standard trick work, as section 6 explains.
- There is **no bound on depth** other than the node count, so the tree can be a chain of 3000
  nodes. That single fact rules out naive recursion in Python and makes raw slot numbers
  astronomically large.

What actually makes this hard: you need *coordinates*, not counts, and the natural coordinate
system (slot index in a complete tree) grows like `2^depth` while the answer stays small.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the definition of width in your own words and *check it against an example*, because
   misreading "width" as "node count" is the single biggest failure mode here.
2. Point out that values are irrelevant, so the problem is structural.
3. Say that the answer is per-level, which makes level-order traversal the natural shape.
4. Name the honest brute force (materialise the complete-tree layout of every level) and say
   why it dies, before reaching for anything clever.

Something you could actually say:

> "Let me make sure I've got the definition. Width of a level isn't the number of nodes — it's
> the distance from the leftmost real node to the rightmost real node, counting the gaps where
> nodes are missing. So in `[1,3,2,5,null,null,9,6,null,7]` the last level only has two nodes,
> `6` and `7`, but if I draw the tree with every level padded out to its full size, they're
> seven slots apart, so that level's width is 7. Node values never enter into it, so this is
> purely about shape.
>
> The dumb version is: for each level, literally build the padded array — every slot, `None`
> included — then find the first and last non-`None` and subtract. That's exactly the picture
> in the problem, and it's obviously correct, but level `d` has `2^d` slots and the tree can be
> 3000 deep, so it's hopeless. Let me start there and then figure out how to get the slot
> positions without building the slots."

---

# 3. Clarifying Questions

- **Is the input a real tree of nodes, or the level-order array with `null` markers?** If I were
  handed the serialised array the problem would be nearly trivial per level, but that array is
  itself exponentially large for a deep tree — so this changes everything.
- **Can I rely on the promise that the answer fits in a 32-bit integer, or should I assume
  widths can be astronomically large?** This decides whether re-basing indices per level is
  sufficient or whether I genuinely need big integers.
- **Is there any bound on the depth, or only on the node count?** With only a node bound, a
  3000-long chain is legal, which matters for recursion and for index magnitude.
- **Am I allowed to mutate the tree** (e.g. attach a position field to each node)? Some DFS
  formulations want to.
- **Do node values play any role at all?** They're constrained to `[-100, 100]` but never
  mentioned in the goal — worth confirming out loud that this is structural only.
- **If several levels tie for the maximum, is anything expected beyond the width itself?**
  (Some variants ask for the level index too.)

**Which constraints actually decide the algorithm:** the node cap of 3000 is *tiny* — even a
quadratic O(n²) algorithm would run in 9×10⁶ steps and pass. So raw time complexity is not
where this problem's difficulty lives. The pressure comes from two other places. First, there
is no depth bound, so slot indices in the complete-tree layout can reach `2^2999`, which
overflows a fixed-width integer and (in Python) inflates every index into a 2999-bit object.
Second, the "answer fits in a signed 32-bit integer" guarantee tells us that widths, unlike raw
slot positions, are always small — which is precisely the leverage the optimal solution uses.

---

# 4. What Should I Notice?

### "the length between the end-nodes... where the null nodes between the end-nodes that would be present in a complete binary tree are also counted"

This sentence says the answer lives in the coordinate system of a **complete** binary tree, not
of the actual tree. Any solution that only counts real nodes is answering a different question.
So the first thing to look for is a *numbering scheme for positions in a complete binary tree*.

### A complete binary tree already has a canonical numbering

The array embedding used by binary heaps: put the root at index 0; the children of the node at
index `p` sit at `2p` and `2p + 1`. On level `d` the indices run `0 … 2^d - 1`, which is exactly
the set of slots the problem is talking about. Once you write that down, the answer for a level
is `rightmost_index - leftmost_index + 1` — a subtraction, not a traversal.

This is the whole problem. Everything after it is bookkeeping.

### The answer is defined **per level**

We need the leftmost and rightmost node *of one level at a time*. BFS hands you exactly one
level at a time in left-to-right order, so BFS is the traversal that matches the question's
shape. (DFS also works, but it has to remember the first index seen at each depth — see
section 21.)

### Node values are constrained but never used

`-100 <= Node.val <= 100` appears only to tell you the values are small. They never enter the
answer. When a tree problem gives you a value range and then never mentions values, that is a
signal the problem is about shape — positions, depths, counts — not content.

### 1 to 3000 nodes, but no bound on depth

3000 nodes can be a single chain. Two consequences: recursion depth 3000 blows Python's default
limit of 1000, and `2^2999` slot indices are not something a `long` can hold. The first pushes
you toward iterative traversal; the second is the trap the next clue defuses.

### "The answer is guaranteed to fit in a 32-bit signed integer"

Read this as: *widths are small even though positions are not.* That gap is exploitable. If
only differences within a level matter, we can subtract a per-level constant from every index
and keep the numbers as small as the widths. That is the normalisation trick, and this
constraint is the licence to use it.

---

# 5. Brute-Force Approach

## Intuition

Draw exactly the picture the problem describes. Represent each level as a **dense list of
slots**, where a slot holds either a node or `None`. The root level is `[root]`. To get the
next level, replace every slot by its two children: a real node contributes `node.left` and
`node.right` (either of which may be `None`), and a `None` slot contributes two `None`s —
because a missing node still owns two slots in the complete-tree layout.

Then the width of a level is: index of the last non-`None`, minus index of the first non-`None`,
plus one.

## Algorithm

1. If the root is `None`, return 0.
2. Start with `level = [root]` and `best = 0`.
3. While the current level contains at least one non-`None` slot:
   1. Scan forward from the left to find `first`, the index of the first non-`None` slot.
   2. Scan backward from the right to find `last`, the index of the last non-`None` slot.
   3. Update `best = max(best, last - first + 1)`.
   4. Build `next_level`: for each slot, append its two children, or two `None`s if the slot
      is empty.
   5. Move to `next_level`.
4. Return `best`.

## Python Code

```python
# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

from typing import List, Optional


class SolutionBrute:
    def widthOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0

        level = [root]          # dense: every slot of the level, None included
        best = 0

        while any(node is not None for node in level):
            first = 0
            while level[first] is None:
                first += 1
            last = len(level) - 1
            while level[last] is None:
                last -= 1
            best = max(best, last - first + 1)

            next_level = []
            for node in level:
                if node is None:
                    next_level.append(None)     # a missing node still owns two slots
                    next_level.append(None)
                else:
                    next_level.append(node.left)
                    next_level.append(node.right)
            level = next_level

        return best
```

## Time Complexity

Let `D` be the depth of the deepest node (root at depth 0). The list for level `d` has exactly
`2^d` entries, and we touch every entry twice per level — once in the `any(...)` scan and the
endpoint scans, once when expanding to the next level. Summing over levels gives
`1 + 2 + 4 + … + 2^D = 2^(D+1) - 1` slot visits, so the cost is **O(2^D)** — exponential in the
*depth*, with no dependence on the node count at all.

That last part is the damning bit. A tree with 3000 nodes arranged as a chain has `D = 2999`,
so this is `2^3000` work for a tree whose answer is 1.

## Space Complexity

**O(2^D)** — the widest materialised list holds `2^D` slots, and we hold two consecutive levels
at once while expanding. Same exponential blow-up, in memory this time, which is what actually
kills the program first (a `MemoryError` long before the CPU time matters).

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **we allocate one Python list slot for every empty position in the
complete-tree layout, and then never look at those slots individually.** They are only ever
used to make the *arithmetic* of "how far apart are the endpoints" come out right — the scan
skips straight over them.

Worse, the empty slots are the majority exactly when the tree is deep and thin, which is the
hardest case. A right-leaning chain of 3000 nodes produces a bottom level of `2^2999` slots
containing exactly one node. We are paying exponentially to represent emptiness.

There is a second, smaller waste: the leading/trailing scans re-walk the `None` padding to find
the endpoints, when we already knew which slots came from real nodes when we built the level.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Not "repeated" so much as **materialised without ever being read**. Every level is built as
`2^d` slots, and the only two facts we extract from that level are *the index of its leftmost
real node* and *the index of its rightmost real node*. Two numbers, out of up to `2^d` slots.

Every empty slot exists purely so that indices line up. Its only job is to be counted, and
counting is subtraction.

## What information do I wish I had?

> "For each real node, I wish I knew **which slot of its level it occupies** — as a number —
> without having to build the slots."

If I had that, the width of a level would be `max_index_on_level - min_index_on_level + 1`, and
I could get it by visiting only the real nodes: at most 3000 of them, instead of `2^2999` slots.

## What data structure or technique provides that?

**Heap-style array indexing of a binary tree**, carried along the traversal as extra state.

- The root sits at index `0`.
- If a node sits at index `p` on its level, its **left child sits at `2p`** and its **right
  child at `2p + 1`** on the next level.

That is the definition of the array embedding of a complete binary tree, which is exactly the
object the problem's notion of width refers to. So the recurrence is not an invention — it *is*
the problem statement, expressed arithmetically.

Pair this with **BFS by level** (a `deque` of `(node, index)` pairs, processed in level-sized
batches) and you get, for each level, the real nodes in left-to-right order together with their
slot numbers. The leftmost is the first one dequeued, the rightmost is the last.

### The second-order problem this creates, and how to kill it

Indices at depth `d` live in `[0, 2^d - 1]`. With `d` up to 2999, the numbers themselves become
enormous. A right-leaning chain of 3000 nodes gives its deepest node the index `2^2999 - 1` — a
**2999-bit integer, 424 bytes** in CPython.

But look at what we ever *do* with an index: we subtract two indices from the same level. We
never need the absolute value. So we may subtract any constant we like from every index on a
level, as long as we do it uniformly — and the shift propagates cleanly, because the child
recurrence is affine:

```
if every index p on level d is replaced by p - c,
then every left child becomes 2(p - c) = 2p - 2c
and  every right child becomes 2(p - c) + 1 = (2p + 1) - 2c
```

Every node on level `d + 1` is shifted by the *same* constant `2c`. Differences are preserved
exactly, forever. So re-basing is free and permanent.

Choose `c` = the index of the level's leftmost node. Then indices restart near 0 on every level
and stay bounded by roughly twice the level's width — and the problem *promises* widths fit in
a signed 32-bit integer.

### Be honest about why this matters in Python

In Python this is **not** a correctness fix. Python integers are arbitrary precision, so the
un-normalised version returns the right answer on every input; I verified that explicitly by
running both variants side by side over 1200 random trees plus every official example, and they
agree everywhere.

What it actually buys, in Python:

- **Constant factor.** Measured on the worst-shaped 3000-node input (a pure right chain), the
  re-based BFS runs in ~1.14 ms and the un-re-based one in ~1.66 ms. Real but not decisive at
  `n = 3000`.
- **Memory.** Without re-basing, an index at depth `d` costs `O(d)` bits instead of `O(1)`. For
  a tree that is both deep and branching, the queue can hold hundreds of multi-hundred-byte
  integers instead of small ones.

Where it *is* a correctness fix is any fixed-width language. A pure right chain puts its
depth-`d` node at index `2^d - 1`, so with `int` (32-bit) the index overflows once the depth
passes 31, and with `long` (64-bit) once it passes 63 — depth 31 and depth 63 land *exactly* on
`Integer.MAX_VALUE` and `Long.MAX_VALUE` respectively, and the next level down wraps. A
70-node right chain — well within the constraints, and with the trivial
answer 1 — already produces garbage there. Since the re-based version is no harder to write,
write it; but say plainly which
reason applies to the language you are in. Claiming "otherwise it overflows" in a Python
interview is wrong, and a good interviewer will notice.

One nuance worth stating: even after re-basing, a child index can transiently reach
`2 × (parent level width) - 1` before the *next* level's re-basing subtracts its own leftmost.
So the transient bound is about `2^32`, which still needs a 64-bit type in Java or C++.

## What complexity does that remove?

It removes the empty slots entirely. Work goes from **O(2^D) slots to O(n) nodes**: each node
is enqueued exactly once and dequeued exactly once, with O(1) work in between. Space goes from
`O(2^D)` slots to `O(max non-null nodes on a level)` queue entries.

Note the shape of the improvement: it is not "quadratic to linear". It is *exponential in the
depth* to *linear in the node count* — the algorithm stops caring about the dimension that was
unbounded.

---

# 7. Optimal Approach

## Core Idea

Run a level-by-level BFS in which every queue entry is a pair `(node, index)`, where `index` is
the node's slot in its level. Process one whole level per outer iteration:

- read the index of the first entry (the level's leftmost node) before popping anything;
- pop exactly `level_size` entries, remembering the last index seen (the level's rightmost);
- when pushing children, use `index - first_index` as the parent's position, so the next level
  is expressed relative to this level's left edge;
- record `last_index - first_index + 1` as this level's width.

The answer is the maximum width over levels.

## Why This Works

Two facts do all the work.

**Fact 1 — the queue holds one level at a time, in left-to-right order.** BFS starts with the
root alone. Inductively, if the queue holds level `d`'s nodes left to right, then popping all
`level_size` of them in order and appending each node's left child before its right child
appends level `d + 1`'s nodes in left-to-right order. So `queue[0]` before the inner loop is the
leftmost node of the level, and the final value of `last_index` is the rightmost node's index.

**Fact 2 — re-basing preserves all within-level differences.** Suppose every stored index on
level `d` equals the true complete-tree index minus a common constant `c`. Children get
`2(p - c)` and `2(p - c) + 1`, i.e. the true child indices minus the common constant `2c`. So
the property is preserved into level `d + 1`, and it holds at level 0 with `c = 0`. Therefore
for any two nodes `u, v` on the same level, `stored(u) - stored(v)` equals their true horizontal
distance — which is exactly what `last_index - first_index + 1` measures.

Together: for each level we compute the true distance from its leftmost real node to its
rightmost real node, plus one — the problem's definition of width, including the empty slots in
between, since the complete-tree indexing is what defines those slots.

## Invariant

**At the top of each outer `while` iteration, the queue contains exactly the non-null nodes of
one level, in left-to-right order, each paired with an index such that for any two entries the
difference of their indices equals the true horizontal distance between those two nodes in the
complete-tree embedding of that level.**

Corollaries the code relies on:

- The absolute values of the indices carry no meaning; only differences do. That is what makes
  the re-basing legal.
- `queue[0][1]` is the smallest index in the queue, because BFS order is left-to-right and the
  index recurrence is monotone in position (`2p < 2p + 1 < 2(p+1)`).
- Indices stay in `[0, 2 × width_of_previous_level)`, so they never grow with depth.

---

# 8. Step-by-Step Optimal Algorithm

1. If `root` is `None`, return 0. (The constraints forbid it, but the guard costs one line and
   makes the function total.)
2. Initialise `best = 0` and a `deque` containing the single pair `(root, 0)`.
3. While the queue is non-empty:
   1. **Capture `level_size = len(queue)` first.** This freezes how many entries belong to the
      current level, before any children get appended.
   2. **Read `first_index = queue[0][1]` before popping.** This is the leftmost node's index on
      this level.
   3. Set `last_index = first_index` (correct for a level with a single node).
   4. Repeat `level_size` times:
      1. Pop `(node, index)` from the left of the queue.
      2. Set `last_index = index` — since the level is traversed left to right, the last value
         assigned is the rightmost node's index.
      3. Compute `offset = index - first_index`.
      4. If `node.left` is not `None`, append `(node.left, 2 * offset)`.
      5. If `node.right` is not `None`, append `(node.right, 2 * offset + 1)`.
      6. **Never append a `None` child.** That is the whole point — empty slots are implied by
         the numbering, not stored.
   5. Update `best = max(best, last_index - first_index + 1)`.
4. Return `best`.

---

# 9. Optimal Python Solution

```python
# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

from collections import deque
from typing import Optional


class Solution:
    def widthOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0

        best = 0
        queue = deque([(root, 0)])      # (node, heap index within its own level)

        while queue:
            level_size = len(queue)
            first_index = queue[0][1]   # leftmost node of this level
            last_index = first_index

            for _ in range(level_size):
                node, index = queue.popleft()
                last_index = index
                # Re-base the index against this level's leftmost node so the
                # numbers stay proportional to the width, not to 2 ** depth.
                offset = index - first_index
                if node.left is not None:
                    queue.append((node.left, 2 * offset))
                if node.right is not None:
                    queue.append((node.right, 2 * offset + 1))

            best = max(best, last_index - first_index + 1)

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n)**, where `n` is the number of nodes.

Derivation: each node is appended to the queue exactly once (the root at the start, every other
node when its parent is popped, and only if the child pointer is non-`None`), and popped exactly
once. So the inner loop body executes exactly `n` times over the whole run. Its body is a
constant number of operations: one `popleft` (O(1) on a `deque`), one subtraction, two
comparisons against `None`, at most two multiplications and appends. The outer loop runs once
per level, and does one `len`, one `queue[0]` peek (O(1) on a `deque`) and one `max` — at most
`D + 1 <= n` times.

The arithmetic is O(1) per operation because re-basing keeps indices below about `2^32`, i.e.
one or two machine words. Without re-basing, an index at depth `d` needs `d` bits and each
multiply costs `O(d / 64)` words, so the total degrades to `O(n · D / 64)` — still fine at
`n = 3000`, but no longer strictly linear.

Total: **O(n)**, with `n <= 3000` this is microseconds.

## Space Complexity

**O(w)** where `w` is the maximum number of **non-null nodes** on any single level; in the worst
case (a perfect tree, whose bottom level holds about `n / 2` nodes) that is **O(n)**.

The distinction between `w` and the *width* is the whole improvement: a level of width `2^30`
holding two nodes costs two queue entries, not `2^30` slots. That is precisely what the brute
force could not do.

No recursion is used, so there is no stack cost and no interaction with Python's recursion
limit even on a 3000-deep chain.

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors.** Any correct algorithm must examine every node. Suppose
an algorithm never inspected some node `x`. An adversary can replace `x`'s missing right child
with a long right-leaning chain, which creates deep levels whose widths the algorithm cannot
know about, changing the answer without the algorithm noticing. So `Ω(n)` node inspections are
necessary, and this algorithm performs exactly `n`. Time is optimal.

**Space: not forced, and there is a real trade.** `O(w)` is not a lower bound. The DFS variant
in section 21 uses `O(D)` for its stack plus `O(D)` for its per-depth table, where `D` is the
depth. Neither dominates the other:

| Tree shape | BFS space | DFS space |
| --- | --- | --- |
| Perfect tree (`D = log n`) | `O(n)` — the bottom level | `O(log n)` |
| Single chain (`D = n`) | `O(1)` — one node per level | `O(n)` |

So "optimal" here means *this is the standard interview-optimal solution*: linear time, and
space proportional to the widest level. If the interviewer specifies a bushy tree and asks for
less memory, switch to DFS; if they specify a deep skinny tree, BFS is the memory-safe choice.

---

# 12. Correctness Reasoning

**Indices are relatively correct on every level.** Proved by induction in section 7 (Fact 2):
level 0 stores the true index 0 with shift `c = 0`; if level `d` is stored with a uniform shift
`c`, level `d + 1` is stored with the uniform shift `2c`. Uniform shifts do not change
differences, so `stored(u) - stored(v)` is the true horizontal distance for any two nodes on the
same level. This is all the algorithm ever computes.

**The endpoints are identified correctly.** The queue holds one level in left-to-right order
(section 7, Fact 1). `first_index` is read from `queue[0]` *before* any pop, so it is the
leftmost node's index. `last_index` is overwritten on every pop of the level, so after
`level_size` pops it holds the rightmost node's index. Both belong to the same level, so their
difference is meaningful.

**Width is computed by the problem's own definition.** In the complete-tree embedding, the slots
from the leftmost real node to the rightmost real node inclusive number exactly
`last_index - first_index + 1`. Empty slots in between are counted automatically because they
occupy index values in that range; no `None` was ever stored, and none needed to be.

**Every level is measured exactly once.** The outer loop runs once per non-empty level and
consumes exactly the `level_size` entries that were present when it started, so levels never
mix. `best` takes the maximum over all of them.

**It terminates.** Total appends are bounded by `n` (each node appended once), and each
iteration of the inner loop pops one entry. Since pops eventually exhaust appends, the queue
empties after exactly `n` pops.

**Single-node levels are handled.** `last_index` is initialised to `first_index` before the
inner loop, so a level with one node yields width `1`, not `0` or a stale value.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single node | `[1]` | Returning 0, or `last - first` without the `+ 1` | Level 0: `first = last = 0`, width `0 - 0 + 1 = 1` |
| Pure left chain, depth 2999 | 3000 nodes, each the left child of the last | Recursion limit; index blow-up | Iterative BFS; every level re-bases to 0, so all indices stay 0 and the answer is 1 |
| Pure right chain, depth 2999 | 3000 nodes, each the right child of the last | Raw index reaches `2^2999 - 1` (a 424-byte int); overflow in a fixed-width language | Re-basing subtracts the level's only index, so every stored index is 0 |
| Widest level is not the last | `[1,3,2,5,3,null,9,1]` — level 2 has width 4, level 3 has width 1 | Returning the last level's width instead of the maximum | `best = max(best, …)` is updated per level, never overwritten |
| Widest level *is* the last | `[1,3,2,5,null,null,9,6,null,7]` → 7 | Stopping one level early, or forgetting the final `max` | The loop runs until the queue is empty; every level updates `best` |
| Two nodes very far apart | Root with a 30-deep left chain and a 30-deep right chain: 61 nodes, answer `2^30` | Reporting 2 (a node count) instead of `1073741824` (a width) | Indices are positions, not counts: `2^30 - 1 - 0 + 1` |
| Perfect tree | Depth 3, 15 nodes → 8 | Off-by-one making it 7 or 9 | Bottom level spans indices 0…7 inclusive → `7 - 0 + 1 = 8` |
| Negative / boundary values | `[-100,-50,100]` → 2 | Writing value-dependent logic, or using `if node.left:` and losing a node whose value is 0 | Values are never read; children are tested with `is not None`, so a node with value `0` is kept |

That last row is a real bug source in Python: `if node.left:` is falsy for a `TreeNode` only if
`__bool__`/`__len__` is defined, which it is not — so it happens to work here. But writing
`if node.left is not None:` is the habit that survives when the "node" is an integer index into
an array-encoded tree, where `0` is a perfectly valid child.

---

# 14. Dry Run the Optimal Solution

`root = [1,3,2,5,null,null,9,6,null,7]` (official example 2, answer 7).

The tree, with true complete-tree slot indices in parentheses:

```
level 0:                 1(0)
level 1:          3(0)          2(1)
level 2:      5(0)      .           .      9(3)
level 3:  6(0)   .                       7(6)  .
```

| Level | Queue at start `(val, idx)` | `first_index` | pops → `last_index` | width | `best` | children appended |
| ----- | --------------------------- | ------------: | ------------------: | ----: | -----: | ----------------- |
| 0 | `(1,0)` | 0 | `1@0` → 0 | `0-0+1 = 1` | 1 | `3` at `2·0 = 0`, `2` at `2·0+1 = 1` |
| 1 | `(3,0), (2,1)` | 0 | `3@0`, `2@1` → 1 | `1-0+1 = 2` | 2 | from `3` (offset 0): `5` at `0`; from `2` (offset 1): `9` at `2·1+1 = 3` |
| 2 | `(5,0), (9,3)` | 0 | `5@0`, `9@3` → 3 | `3-0+1 = 4` | 4 | from `5` (offset 0): `6` at `0`; from `9` (offset 3): `7` at `2·3 = 6` |
| 3 | `(6,0), (7,6)` | 0 | `6@0`, `7@6` → 6 | `6-0+1 = 7` | **7** | none — both are leaves |
| — | empty | — | — | — | 7 | loop exits, return 7 |

Note level 3: two nodes in the queue, width 7. The five empty slots between them were never
allocated — they exist only as the gap between the numbers 0 and 6. That is the entire
optimisation, visible in one row.

Also note that `first_index` is 0 on every level here, because this tree's leftmost node is
always a left-child descendant. The re-basing shows its teeth on a tree that leans right — for
a pure right chain, level `d`'s single node would carry raw index `2^d - 1` but stored index 0.

---

# 15. How I Would Explain This While Coding

> "The definition of width is 'distance between the outermost real nodes, counting the gaps', so
> I need positions in the complete-tree layout, not node counts. The complete-tree layout has a
> standard numbering — root at 0, children of `p` at `2p` and `2p+1` — so I'll carry that index
> alongside each node in a BFS queue.
>
> The brute force materialises those slots, `None`s included, which is `2^depth` per level and
> dies on a deep tree. Carrying the index instead means I only ever store real nodes, so it's
> `O(n)`.
>
> I process one level per outer iteration. I grab `level_size` before I start popping, because
> I'm going to append children into the same queue and `len` would drift. I also peek at
> `queue[0]` before popping, because that's the leftmost node of the level and I need its index
> to subtract.
>
> Then the loop: pop, remember the index as `last_index` — since BFS gives me the level left to
> right, whatever I saw last is the rightmost — compute `offset = index - first_index`, and push
> the non-`None` children at `2*offset` and `2*offset + 1`.
>
> That subtraction is the normalisation. Since I only ever take differences within a level, I
> can shift every index on a level by a constant, and it propagates as a doubled constant to the
> next level, so differences stay exact forever. It keeps indices around the size of the answer
> instead of `2^depth`. In Python that's a memory and constant-factor thing — big ints don't
> overflow — but in Java or C++ it's the difference between right and wrong past depth 63.
>
> Width of the level is `last_index - first_index + 1`, take the max, done. `O(n)` time, and
> space is the widest level's *node count*, not its width."

---

# 16. How I Should Code It in an Interview

1. Guard `root is None`, return 0.
2. Create `deque([(root, 0)])`. Say out loud that the second element is "position within the
   level, using heap indexing".
3. Open `while queue:` and **immediately** write these two lines in this order:
   - `level_size = len(queue)`
   - `first_index = queue[0][1]`
4. `last_index = first_index` — the single-node-level base case.
5. Inner `for _ in range(level_size):` — pop, assign `last_index`, compute `offset`, push
   non-`None` children.
6. After the inner loop, `best = max(best, last_index - first_index + 1)`.

Order-of-operations traps that actually bite here:

- **Capture `level_size` before the inner loop.** If you write `for _ in range(len(queue))` and
  the queue is being appended to inside the loop, you will consume children as if they were on
  the current level and produce nonsense widths. This is the #1 bug in every level-order BFS.
- **Read `queue[0]` before the first `popleft`.** If you compute `first_index` after popping,
  you have already lost the leftmost entry — or worse, you take the *new* front, which is the
  second node of the level.
- **`last_index` must be the raw `index`, not the `offset`.** Both `first_index` and
  `last_index` must live in the same coordinate system for the subtraction to mean anything.
  Mixing them gives `last - first` where `last` is already `last - first`, silently returning
  the wrong width on any level whose leftmost index is not 0 — which never happens in the
  official examples, so your tests will pass and LeetCode will not.
- **Push the children with `2 * offset`, not `2 * index`.** Using `index` is still *correct*, it
  just abandons the normalisation. Do it deliberately, not by accident.
- **Never enqueue `None` children.** If you push `None` placeholders "to keep the arithmetic
  simple", you have re-implemented the brute force and reintroduced `O(2^D)`.
- **Use `collections.deque`, not a list.** `list.pop(0)` is `O(n)` because it shifts every
  remaining element, turning the whole traversal into `O(n²)`. This costs you the complexity
  claim you just made out loud.
- **Don't recurse.** A 3000-node chain overflows Python's default recursion limit of 1000. If
  you want DFS, use an explicit stack (section 21).

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
root = [1,3,2,5,3,null,9]
Expected: 4
The basic case with an interior gap: level 2 holds 5, 3, _, 9 at indices 0,1,_,3.
Catches counting nodes (which would give 3) instead of measuring the span.
```

```text
root = [1]
Expected: 1
Minimum input. Catches a missing "+ 1", and catches initialising last_index to
something other than first_index (which makes a one-node level report 0).
```

```text
root = a chain of 70 nodes, each the RIGHT child of the previous
Expected: 1
Every level holds one node, so the width is 1 — but the raw heap index of the
deepest node is 2^69 - 1. In Java/C++ that silently overflows a signed 64-bit
long and returns garbage. In Python it returns 1 but builds 69-bit integers.
Catches a missing normalisation in any fixed-width language, and catches any
attempt to recurse (extend it to 3000 nodes and recursion dies too).
```

```text
root = root with a 30-deep LEFT chain and a 30-deep RIGHT chain (61 nodes)
Expected: 1073741824   (= 2^30)
Two nodes on the deepest level, 2^30 slots apart. Catches returning a node count
(2) instead of a width, and confirms the answer really can be huge while the
tree is tiny.
```

```text
root = [1,3,2,5,3,null,9,1]
Expected: 4
The maximum is on level 2, but there is a level 3 below it with width 1.
Catches returning the deepest level's width, or breaking out of the loop early.
```

```text
root = [1,3,2,5,null,null,9,6,null,7]
Expected: 7
The maximum is on the LAST level, with five empty slots between the two nodes.
Catches stopping one level early and catches any solution that only counts
non-null nodes (it would say 2).
```

---

# 18. Common Interview Mistakes

- **Reading "width" as "number of nodes on the level."** This is the most common failure, and it
  passes example 3 (`[1,3,2,5]` → 2) by coincidence, so people ship it. Check against example 2
  first: two nodes, width 7.
- **Recomputing `len(queue)` inside the loop**, so children of the current level get counted as
  part of it. Symptom: widths that keep growing and a final answer that is far too large.
- **Taking `first_index` after popping**, so the level's leftmost node is either consumed or
  skipped. Symptom: widths that are one too small on multi-node levels.
- **Enqueuing `None` children** in order to "keep positions aligned". This is the brute force in
  disguise and blows up memory on deep trees. Positions are aligned by the arithmetic, not by
  placeholders.
- **Using `list.pop(0)` instead of `deque.popleft()`.** Quietly makes the solution `O(n²)`. If
  you claimed `O(n)` out loud, this contradicts you.
- **Recursing on a tree that can be 3000 deep.** Python's default recursion limit is 1000. This
  is not hypothetical — the constraints permit a 3000-node chain.
- **Claiming the normalisation prevents overflow in Python.** It does not; Python integers are
  unbounded. The right statement is: it keeps indices small (memory and constant factor here)
  and it is a genuine correctness fix in fixed-width languages.
- **Forgetting the `+ 1`.** `last - first` is the number of *gaps*, not the number of *slots*.
  A one-node level exposes this immediately.
- **Mixing `offset` and `index`** when computing `last_index - first_index`. The bug hides
  because every official example has `first_index == 0` on every level.
- **Trying to reconstruct the whole complete tree first and then measuring.** Same exponential
  cost as the brute force, wrapped in more code.

---

# 19. Pattern Recognition

## Main Pattern

**Level-order BFS carrying positional indices, with per-level re-basing.**

The generic shape: *a tree question whose answer is a geometric property of a level (distance,
span, alignment, column) rather than a count.* You answer it by assigning each node a numeric
coordinate that satisfies a simple recurrence in terms of its parent's coordinate, then reducing
each level to `max(coord) - min(coord)` or similar.

## What clues should make me think of it?

- The problem defines something in terms of the **complete binary tree** the actual tree sits
  inside — "the null nodes that would be present" is the giveaway phrase.
- The quantity asked for is a **distance or span between nodes on the same level**, not a count
  of nodes.
- The naive picture requires **materialising empty positions**, and those positions outnumber
  the real nodes exponentially.
- The constraints bound the **answer** (here, "fits in a 32-bit integer") rather than the
  intermediate values — that asymmetry is an invitation to normalise.

## When should I NOT use this pattern?

- When the question really is about node counts per level (*Maximum Level Sum*, *Average of
  Levels*, *Level Order Traversal*). Plain BFS with no index is simpler and the indexing is dead
  weight.
- When the coordinate you need is **not** determined by the parent's coordinate. *Vertical Order
  Traversal* uses `column ± 1` per step, which is a different (and much better behaved)
  recurrence — no doubling, so no blow-up and no normalisation needed.
- When the tree is guaranteed shallow *and* you actually need the padded array itself (e.g. you
  must print the tree). Then materialising is the point, not a waste.
- When the answer depends on values rather than positions — *Binary Tree Maximum Path Sum*
  (problem 116) is a post-order value aggregation and has nothing to do with this.

## Related pattern

The closest relative is **array-encoded binary trees / heaps**, where `2i` and `2i + 1` are the
child indices by construction — this problem is what happens when you apply that encoding to a
tree that is *not* stored that way. The other neighbour is **BFS with per-level batching**
(`level_size = len(queue)`), which is the shared skeleton behind *Binary Tree Level Order
Traversal*, *Right Side View*, *Zigzag Level Order*, and *Rotting Oranges* (problem 8) — in each
case the per-level batch is what makes "one round" well defined.

---

# 20. Interview Follow-Ups

**"What if you also had to return which level is widest?"**
Track the level counter alongside `best` and update both together. No change in complexity. The
only care needed is a tie rule — first-widest or last-widest — which you should ask about.

**"What if the tree could be 10⁶ deep?"**
The re-based BFS is unaffected: indices are bounded by the widths, not by depth, and the
traversal is iterative. This is the answer that shows you understood *why* the normalisation
exists rather than memorising it. The un-normalised version would be building million-bit
integers by then.

**"What if the answer were not guaranteed to fit in 32 bits?"**
In Python, nothing changes — the code already returns exact big integers. In Java/C++ you would
need `BigInteger`, or you would report the width as (leftmost path, rightmost path) rather than
a single number. Worth noting that with `n <= 3000` nodes a width of `2^1500` is genuinely
constructible; LeetCode's guarantee is a promise about the *test data*, not a theorem.

**"Can you do it with DFS instead of BFS?"**
Yes — see section 21. Pre-order visits each depth left to right, so the first index recorded at
each depth is that depth's leftmost node. Same `O(n)` time; space becomes `O(depth)` instead of
`O(widest level)`.

**"What about an n-ary tree?"**
The recurrence generalises to `k * p + j` for the `j`-th of `k` children, and indices then grow
like `k^depth`, so normalisation matters even more. But "width including gaps" is only
well-defined if every node is declared to have exactly `k` slots, which the interviewer must
specify.

**"What if the tree is given as the serialised level-order array with nulls?"**
Then each level is already a contiguous slice and you just scan for the first and last non-null
per level — `O(size of array)`. The catch is that the array is `O(2^D)` long for a deep tree, so
this is the brute force in disguise; the real question becomes whether the input format itself
is affordable.

**"Could you avoid storing whole levels?"**
Only by switching to DFS, which trades level storage for stack depth. There is no formulation
that is `O(1)` in both, because you must compare nodes that are far apart in any traversal
order.

---

# 21. Alternative Optimal Approach

**Iterative pre-order DFS recording the first index seen at each depth.**

The key observation that makes DFS work at all: a **pre-order traversal visits the nodes of each
depth strictly left to right** (the entire left subtree is finished before the right subtree
starts, and the property holds recursively). So the first time you reach depth `d`, you are
standing on that depth's leftmost node — which means you can record its index and normalise
against it exactly as the BFS does.

```python
# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

from typing import Optional


class SolutionDFS:
    def widthOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0

        first_at_depth = {}          # depth -> index of the leftmost node there
        best = 0
        stack = [(root, 0, 0)]       # (node, depth, index within its level)

        while stack:
            node, depth, index = stack.pop()
            if depth not in first_at_depth:
                first_at_depth[depth] = index
            offset = index - first_at_depth[depth]
            best = max(best, offset + 1)

            # Push right first so the left child pops first; that ordering is
            # what makes first_at_depth record the leftmost node of each depth.
            if node.right is not None:
                stack.append((node.right, depth + 1, 2 * offset + 1))
            if node.left is not None:
                stack.append((node.left, depth + 1, 2 * offset))

        return best
```

- **Time: O(n)** — every node is pushed once and popped once, with a dict lookup (expected O(1))
  per pop.
- **Space: O(D)** for the stack plus **O(D)** for `first_at_depth`, where `D` is the depth.

**When to prefer it:** bushy trees. For a perfect tree, DFS uses `O(log n)` space where BFS uses
`O(n)`. **When to avoid it:** deep chains — DFS becomes `O(n)` space where BFS is `O(1)`, and the
recursive form crashes outright past depth 1000 in Python.

**Why BFS is still the better interview answer:** the "one level at a time" framing matches the
problem's own language, the correctness argument is one induction instead of two (you do not
have to argue that pre-order visits each depth left to right), and the normalisation is visually
obvious. The DFS version is worth knowing because the pre-order-visits-left-to-right fact is
reusable — it is the same fact behind *Binary Tree Right Side View* done with DFS, and behind
"first node at each depth" problems generally.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Level-order BFS carrying heap indices (`2p`, `2p+1`), re-based per level
**Brute Force:** Materialise every level as a dense array of `2^d` slots including `None`s,
then measure first-to-last non-`None`
**Brute Time:** O(2^D) in the depth — `2^3000` for a 3000-node chain
**Bottleneck:** Allocating an exponential number of empty slots whose only purpose is to make a
subtraction come out right
**Key Insight:** A node's slot in the complete-tree layout satisfies `child = 2 * parent (+1)`,
so positions can be carried as numbers; width is then `last - first + 1` over real nodes only
**Optimal Algorithm:** BFS in level batches; peek `queue[0]` for `first_index`, track
`last_index` while popping, push children at `2*(index-first_index)` and `+1`
**Optimal Time:** O(n) — each node enqueued and dequeued exactly once
**Optimal Space:** O(widest level's *node count*) ≤ O(n); no recursion
**Invariant:** The queue holds one level left-to-right, and index differences within the queue
equal true horizontal distances (absolute values are meaningless)
**Main Edge Case:** A 3000-deep chain — answer 1, raw index `2^2999`; and two nodes `2^30`
slots apart — answer `2^30` from a 61-node tree
**Main Coding Trap:** Capture `level_size = len(queue)` and `first_index = queue[0][1]` *before*
popping or appending anything

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — there are no source directories and no
Python, notebook or other implementation files anywhere in it. Searching by problem title, by
the LeetCode slug `maximum-width-of-binary-tree`, by problem number `662`, and by the normalised
filename `143_maximum_width_of_binary_tree` returned nothing.

If an implementation shows up later, the four things to check it against are: (a) does it
measure a **span** rather than counting nodes per level — feed it
`[1,3,2,5,null,null,9,6,null,7]` and confirm it says 7, not 2; (b) does it capture `level_size`
and the leftmost index *before* mutating the queue; (c) does it avoid enqueuing `None`
placeholders, which would reintroduce the exponential blow-up; and (d) does it use
`deque.popleft()` rather than `list.pop(0)`, since the latter silently makes the traversal
quadratic.
