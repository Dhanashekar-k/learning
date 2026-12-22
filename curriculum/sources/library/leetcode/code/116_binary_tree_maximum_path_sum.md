# Binary Tree Maximum Path Sum

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/binary-tree-maximum-path-sum
**Topics:** Dynamic Programming, Tree, Depth-First Search, Binary Tree, DP on Trees
**Main Pattern:** Post-order tree DP where the recursion **returns one quantity and records another**
**CSV Position:** 116
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given a binary tree. A **path** is any sequence of nodes in which consecutive nodes are
joined by an edge and no node repeats. We must return the largest possible sum of node values
over all non-empty paths.

The wording carries four decisions:

- **"Each pair of adjacent nodes has an edge connecting them."** Edges are undirected here.
  The path is free to walk from a node *up* to its parent, not only down to a child. So a path
  is a simple path in the tree viewed as an undirected graph — not a root-to-leaf path, not a
  top-down path.
- **"A node can only appear in the sequence at most once."** No revisiting. Combined with the
  previous point this means a path goes up for a while and then down for a while, and it
  changes direction **at most once**. It can never fork.
- **"The path does not need to pass through the root."** The answer can live entirely inside
  some subtree. That kills any plan that computes one number at the root and returns it.
- **"Non-empty path."** A single node is a legal path. So the answer is never "nothing", and
  crucially **the answer may be negative** — for `root = [-3]` it is `-3`, not `0`.

Constraints: `1 <= number of nodes <= 3 * 10^4` and `-1000 <= Node.val <= 1000`.

Negative values are the entire difficulty. If every value were positive, the best path would
simply grab everything it could reach, and the problem would be mechanical. Because values can
be negative, every time the algorithm considers extending a path it must be willing to say
"no, that direction makes things worse, I will stop here". Turning that willingness into code
is what the problem tests.

Bounds on the answer: at most `3 * 10^4 * 1000 = 3 * 10^7` in magnitude. That fits in a 32-bit
int, so there is no overflow story to tell even in Java or C++ — worth knowing so you do not
waste interview time on it.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate what a path is *in your own words*, and stress the two properties that matter: it
   may bend upward through a common ancestor, and it may skip the root entirely.
2. Confirm that values can be negative and that a single node counts, then immediately name the
   consequence: the answer can be negative, so I cannot initialise my running best at 0.
3. Draw a 3-node example and a 5-node example where the answer avoids the root.
4. Name the brute force — enumerate the pairs of endpoints — and its cost, before optimising.

Something you could actually say:

> "A path here is just a simple path in the tree treated as an undirected graph — I can walk up
> to a common ancestor and back down the other side, but I can't repeat a node, so the path
> bends at most once. It doesn't have to include the root. Values can be negative and a
> single node is a valid path, so the answer can be negative — for a one-node tree holding
> `-3` the answer is `-3`, not `0`. The direct approach is: every path is decided by its two
> endpoints, so try all pairs. That's quadratic-ish. Let me write that, then look at what it
> recomputes."

---

# 3. Clarifying Questions

- Can node values be negative? *(Yes — and this is the only question that really changes the
  code. Ask it first.)*
- Does a single node count as a path? Can the answer be negative, or should an all-negative
  tree return 0? *(Single node counts; the answer can be negative. Some interviewers pose the
  0-floor variant deliberately — get this pinned down before you code.)*
- Do you want the sum only, or the actual sequence of nodes?
- Is this a BST? *(No. There is no ordering to exploit, so nothing about the values' positions
  helps.)*
- How deep can the tree get — do I need to worry about Python's recursion limit? *(With
  `3 * 10^4` nodes it can be a single chain, so this is a real question, not a nitpick.)*
- Are there parent pointers? *(No. That rules out an O(1)-space upward walk.)*

**Which constraints decide the algorithm:** `n` up to `3 * 10^4` puts an O(n²) enumeration at
`9 * 10^8` node visits — far beyond a Python time limit, so the target is a single O(n)
traversal. Values down to `-1000` force the "stop extending" logic and forbid seeding the
answer with 0. A possible depth of `3 * 10^4` versus CPython's default recursion limit of 1000
is what makes the iterative variant in section 21 worth knowing.

---

# 4. What Should I Notice?

### "Adjacent nodes joined by an edge" + "no node appears twice"

That is the textbook definition of a **simple path in an undirected graph**, and in a tree there
is exactly one simple path between any two nodes. So the set of candidate paths is in bijection
with the set of unordered pairs of nodes (plus the single nodes). That is Θ(n²) candidates —
enumerable, which gives you a guaranteed-correct baseline, and quadratic, which tells you what
to beat.

### "The path does not need to pass through the root"

The answer is a **maximum over local structures**, not a value that flows out of the root.
That is the standard cue for "traverse the whole tree, compute a candidate at every node, and
keep a running maximum in a variable outside the recursion". Whenever a tree problem says the
answer can be anywhere, expect the recursion's return value and the final answer to be two
*different* things.

### A path in a rooted tree bends at most once, at a unique node

Root the tree and look at any path. Among its nodes there is exactly one of minimum depth —
call it the **peak**. Everything else on the path hangs below the peak, and because no node
repeats, the path leaves the peak downward at most twice: once into the left subtree, once into
the right. So:

> **every path = (a downward path in the left subtree, possibly empty) + (the peak) +
> (a downward path in the right subtree, possibly empty).**

This is the observation that collapses Θ(n²) endpoint pairs into **n candidate peaks**. Every
node gets one shot at being the peak, and the best path overall is the best of those n
candidates.

### Values can be negative

Extending a path is no longer free. An arm whose best downward sum is negative should simply
not be taken — and it *can* be refused, because both arms are allowed to be empty. That single
sentence is where `max(gain, 0)` comes from. Note what it does **not** license: the peak's own
value is compulsory (the path must contain the peak), so `node.val` is never clamped, and the
global answer is never clamped either.

### A path cannot fork

If a node's best local path uses **both** arms, that path is finished — its parent cannot extend
it, because arriving from the parent would make three edges meet at the node and the sequence
would have to repeat a node to cover them all. So the value a node hands upward may contain
**at most one** arm, while the value it offers the global answer may contain **both**. Two
different quantities computed from the same two numbers. Recognising that split is the problem.

### `n` up to `3 * 10^4` with no balance guarantee

A chain of 30,000 nodes is legal input. A recursive DFS is 30,000 frames deep. Keep it in mind
for section 21.

---

# 5. Brute-Force Approach

## Intuition

Take the definition literally. A path is decided by its two endpoints, so enumerate endpoints.
The cleanest way to do that without any cleverness is to stop thinking of the input as a rooted
binary tree at all: build the undirected adjacency (each node linked to its parent and its
children), then from every node run a DFS that never steps back onto the node it just came
from. In a tree, such a walk reaches each other node exactly once, along the unique path between
them, so the running sum when it arrives at `v` is precisely the sum of the path `start -> v`.
Take the maximum over every arrival.

Each path is enumerated twice — once from each endpoint — which costs a constant factor and
does not affect a maximum.

## Algorithm

1. Walk the tree once and build `neighbours`, a dict from node to the list of nodes adjacent to
   it (its children **and** its parent).
2. Set `best = -infinity`.
3. For every node `start` in the tree:
   1. Run a DFS from `start` carrying `running_sum` and the node we came from.
   2. On entering a node, add its value to `running_sum` and update `best` with it — that
      accounts for the path `start -> this node`.
   3. Recurse into every neighbour except the one we came from.
4. Return `best`.

## Python Code

```python
# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

from typing import Optional


class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        # Step 1: forget "binary tree" and build the undirected graph, so that a
        # path is just a simple path between two nodes in any direction.
        neighbours = {}

        def collect(node):
            neighbours.setdefault(node, [])
            for child in (node.left, node.right):
                if child is not None:
                    neighbours[node].append(child)
                    neighbours.setdefault(child, []).append(node)
                    collect(child)

        collect(root)

        # Step 2: from every node, walk outwards without ever stepping back onto
        # the node we came from. In a tree, each simple path starting at `start`
        # ends at a distinct node, so this one walk enumerates all of them.
        best = float('-inf')

        def walk(node, came_from, running_sum):
            nonlocal best
            running_sum += node.val
            best = max(best, running_sum)  # the path start -> node
            for nxt in neighbours[node]:
                if nxt is not came_from:
                    walk(nxt, node, running_sum)

        for start in neighbours:
            walk(start, None, 0)

        return best
```

## Time Complexity

Building `neighbours` touches each node and each edge once: **O(n)**.

The `walk` from a fixed `start` visits every node of the tree exactly once — it cannot revisit,
because the only way back into an already-visited region is through `came_from`, which is
excluded, and a tree has no cycles. So one walk is **O(n)**, and we run one per starting node:
**O(n²)** overall, or about `9 * 10^8` node visits at the constraint limit. In Python that is
minutes, not seconds.

## Space Complexity

**O(n)** for the adjacency dict (n keys, 2·(n−1) list entries in total), plus the recursion
stack. Both `collect` and `walk` recurse to the depth of the structure, which is O(n) for a
chain, so **O(n)** overall.

## Why This Approach Is Too Slow / Not Ideal

Name the waste precisely. Pick any edge `(x, parent(x))` and any node `s` outside `x`'s subtree.
Every walk starting at such an `s` eventually crosses that edge and then re-explores the whole
of `x`'s subtree, re-adding exactly the same values in exactly the same order it did on the
previous walk. **The best downward sum inside `x`'s subtree is recomputed from scratch once per
starting node** — up to `n` times — and the recomputation is bit-for-bit identical every time,
because nothing about the subtree changed between walks.

There is a second, structural waste sitting on top of that: we examine Θ(n²) endpoint pairs even
though section 4 already showed there are only `n` distinct peaks to consider. We are indexing
the search by the wrong thing.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two layers of repetition, and it is worth separating them because they are removed by two
different ideas.

**Layer 1 — the wrong index.** The brute force iterates over *pairs of endpoints*. But by the
peak decomposition, a path is fully described by `(peak, best left arm, best right arm)`. There
are `n` peaks. Iterating over pairs means that the path `a -> ... -> p -> ... -> b` and the path
`a -> ... -> p -> ... -> c` are discovered by two separate walks that share the whole
`a -> ... -> p` prefix and rediscover it independently.

**Layer 2 — recomputed subtree sums.** Even after fixing the peak, "what is the best downward
path starting at this child?" is a question the brute force answers by traversal, over and over.
Concretely, in a left chain `1 -> 1 -> 1 -> ... -> 1`, the walk from the top adds up the whole
chain; the walk from the second node adds up all but one element of the same chain; and so on.
The `k`-th element of the chain is added `Θ(n)` times.

## What information do I wish I had?

> "When I am standing at node `x`, I wish I already knew, in O(1), the largest sum of a path
> that **starts at `x` and only walks downward**."

Call that quantity `down(x)`. Why is it the right wish? Fix a peak `p`. The path through `p`
consists of `p` itself plus a downward path into the left subtree plus a downward path into the
right subtree, and those two arms live in **disjoint** subtrees — no node can be in both — so
they can be maximised completely independently. Therefore

```
best path peaking at p  =  p.val + max(down(p.left), 0) + max(down(p.right), 0)
```

The `max(..., 0)` is the "I refuse this arm" clause. It is legal because an arm is allowed to be
empty (the path may stop at `p`), and it is *necessary* because a negative arm strictly reduces
the sum. If all values were positive, both clamps would be dead code — the clamps exist purely
to handle negatives. And note carefully what is *not* clamped: `p.val` is added unconditionally,
because a path that peaks at `p` contains `p` by definition.

## What data structure or technique provides that?

No exotic structure — the wish is granted by a **recurrence plus post-order evaluation**.

A downward path from `x` either stops at `x`, or steps into one child and continues downward
optimally from there. So:

```
down(x) = x.val + max(down(x.left), down(x.right), 0)
```

with `down(None)` treated as 0 (an absent child offers nothing). Every `down(x)` depends only on
its children's values, so a single **post-order DFS** — children first, then the node — computes
all of them in one pass. The call stack *is* the data structure; the recursion's return value
carries `down` upward, and no table is needed, because each `down(child)` is consumed exactly
once, immediately, by its parent.

Now the two-quantities split, which is the whole point of the problem. At each node, from the
same two clamped numbers `left_gain` and `right_gain`, compute:

| | expression | why |
| - | ---------- | --- |
| **CONTRIBUTE** to the global answer | `node.val + left_gain + right_gain` | the path peaks here, so it may use both arms |
| **RETURN** to the parent | `node.val + max(left_gain, right_gain)` | the parent will extend this path upward, and a path cannot fork, so at most one arm may come along |

The contributed value can never be returned, and the returned value is usually not the answer.
That is why the answer has to be accumulated in a variable outside the recursion (`nonlocal
best`) rather than propagated as a return value.

## What complexity does that remove?

The `n` independent traversals collapse into one. Each node is entered exactly once, does O(1)
arithmetic, updates one running maximum, and returns one integer: **O(n²) → O(n) time**. Space
falls from the O(n) adjacency map to just the O(h) call stack, so on a balanced tree it becomes
O(log n).

It also removes the need for the undirected view entirely. The brute force needed parent links
to walk upward; the optimal version never walks upward, because "the path goes up and comes
back down" is re-expressed as "the path is assembled at its peak from two downward pieces".

---

# 7. Optimal Approach

## Core Idea

One post-order DFS. At every node, ask the two children for their best downward sums, clamp each
at 0, and then do two separate things with them: offer `node.val + left + right` to a global
maximum (the path that peaks here), and return `node.val + max(left, right)` to the parent (the
path that continues upward). Return `best` at the end — not the recursion's value.

## Why This Works

Three facts, chained:

1. **Every path has exactly one peak.** Take the node of minimum depth on the path. It is
   unique: if two distinct nodes on the path both had minimum depth, the unique tree path
   between them would pass through their lowest common ancestor, which has strictly smaller
   depth and also lies on our path — contradicting minimality.
2. **Given the peak, the two arms are independent and each may be empty.** They live in
   disjoint subtrees, so maximising the whole is maximising each part separately, and
   `max(down(child), 0)` is exactly "the best arm, or no arm".
3. **`down` is correctly computed bottom-up.** Induction on subtree height: for a leaf, the only
   downward path is the leaf itself, and the code returns `val + max(0, 0) = val`. For an
   internal node, by the inductive hypothesis both children's returns are correct, so
   `val + max(left_gain, right_gain)` is the best of "stop here", "go left optimally", "go right
   optimally".

Since the DFS visits every node, every peak is tried, so the maximum over peaks — which by (1)
and (2) is the maximum over all paths — is found.

## Invariant

**When `best_downward(x)` returns:**

- its **return value** equals the maximum sum over all paths that start at `x` and move only
  downward (this value is always ≥ `x.val`, since stopping at `x` is one of the options), and
- **`best`** equals the maximum path sum over all paths whose peak lies in the part of the tree
  already traversed — and `best` is only ever assigned the sum of a path that genuinely exists.

The second half is what makes the final `return best` correct: once the root's call returns, the
"part already traversed" is the whole tree, so `best` is the maximum over all peaks, i.e. over
all paths.

---

# 8. Step-by-Step Optimal Algorithm

1. Create `best = float('-inf')` in the outer scope. It must be `-inf`, not `0`, because a tree
   of all-negative values has a negative answer.
2. Define a helper `best_downward(node)` that returns the best sum of a downward path starting
   at `node`, and declares `nonlocal best`.
3. If `node is None`, return 0. (An absent child contributes nothing, and the clamp in step 4
   would keep it at 0 anyway.)
4. Recurse on the left child and clamp: `left_gain = max(best_downward(node.left), 0)`.
   Recurse on the right child and clamp the same way. Clamping **at the call site** keeps the
   returned quantity honest — the function's own return value is a real path sum, never a
   fabricated 0.
5. Update the global answer with the path that peaks here:
   `best = max(best, node.val + left_gain + right_gain)`.
6. Return `node.val + max(left_gain, right_gain)` — the peak's value plus at most one arm.
7. Call `best_downward(root)` **for its side effect** and then `return best`. Returning the
   helper's value instead is a classic and silent bug.

---

# 9. Optimal Python Solution

```python
# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

from typing import Optional


class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        best = float('-inf')  # answer over all paths - never clamped at 0

        def best_downward(node) -> int:
            """Largest sum of a path that starts at `node` and only walks down."""
            nonlocal best
            if node is None:
                return 0

            # A negative arm is worse than no arm at all, so clamp it to 0.
            left_gain = max(best_downward(node.left), 0)
            right_gain = max(best_downward(node.right), 0)

            # CONTRIBUTE: the path that peaks here may use both arms, so it can
            # never be extended upwards. It only ever updates the global answer.
            best = max(best, node.val + left_gain + right_gain)

            # RETURN: the value handed to the parent may use at most one arm,
            # because the parent extends this path upwards and a path cannot fork.
            return node.val + max(left_gain, right_gain)

        best_downward(root)
        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** `best_downward` is called once per node plus once per empty child slot; a binary tree
with `n` nodes has exactly `n + 1` empty slots, so the total number of calls is `2n + 1`. Each
call does a fixed amount of work outside its recursive calls: two comparisons for the clamps,
two additions and a comparison for `best`, one comparison and one addition for the return. That
is O(1) per call, giving `T(n) = T(n_left) + T(n_right) + O(1)`, which unrolls to O(n).

Contrast with the brute force's `n` separate O(n) traversals — the entire gain comes from each
node being *entered* once instead of `n` times.

## Space Complexity

**O(h)**, where `h` is the height: the recursion stack holds one frame per node on the current
root-to-node path, and each frame holds a constant number of integers. No dictionary, no
adjacency list, no output array.

- Balanced tree: `h = O(log n)` — about 15 frames at `n = 3 * 10^4`.
- Degenerate chain: `h = n = 3 * 10^4` frames, which exceeds CPython's default recursion limit
  of 1000. This is a real failure mode on legal input, not a theoretical one; section 21 gives
  the iterative version that avoids it.

---

# 11. Why Is This Optimal?

**Time: yes, with a lower-bound argument.** Any correct algorithm must read every node's value.
Suppose it skipped node `v`. An adversary sets `v.val` to `+1000` in one instance and `-1000` in
another, leaving everything else identical; a single-node path at `v` alone can make the answers
differ. Since the algorithm never read `v`, it produces the same output for both, so it is wrong
on one of them. Reading `n` values costs Ω(n), and this algorithm is O(n) — optimal up to
constant factors.

**Space: O(h) is the practical floor, not a proven one.** Any traversal of an ordinary binary
tree without parent pointers must remember how to get back up, and that memory is the stack.
O(1)-space traversal is possible only if you may temporarily rewrite child pointers (Morris
threading) — that mutates the input, is fiddly to adapt to post-order, and is not what this
question is asking. Call this the standard interview-optimal solution: linear time, stack-height
space, and one pass.

---

# 12. Correctness Reasoning

**It never reports a sum that is not a real path.** `best` is only ever assigned
`node.val + left_gain + right_gain`. Each gain is either 0 (take no arm) or the return value of
a child's call, which by the invariant is the sum of a genuine downward path starting at that
child. Gluing "a downward path in the left subtree", `node`, and "a downward path in the right
subtree" produces a connected sequence with no repeats — the left and right pieces are in
disjoint subtrees and neither contains `node`. So every candidate is achievable, and the
algorithm can never overestimate.

**It never misses the true best path.** Let `P` be an optimal path and let `p` be its peak
(unique, by the argument in section 7). `p` is visited by the DFS. Write `P` as `L + p + R`,
where `L` is `P`'s portion inside `p`'s left subtree and `R` its portion inside the right — both
possibly empty, both downward paths starting at the corresponding child. When the call at `p`
runs, `left_gain ≥ sum(L)` (either `L` is empty and `left_gain ≥ 0`, or `L` is a downward path
from `p.left` and the clamped return is at least its sum), and likewise `right_gain ≥ sum(R)`.
Hence the candidate offered at `p` is at least `sum(P)`. Combined with the previous paragraph
(no overestimate), `best = sum(P)`.

**The clamp is safe, not lossy.** Discarding an arm with a negative best sum can only be
correct: the alternative — including it — would produce a strictly smaller total, and the
resulting shorter path is still a valid path because arms are optional.

**The return value cannot smuggle a forked path upward.** The return uses `max(left_gain,
right_gain)`, a single arm. So any path the parent builds by extending this value has exactly
one edge going down from this node and one going up to the parent — degree 2, as a path
requires.

**It terminates.** Each call recurses only into strictly smaller subtrees, and `None` is the
base case.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single node, negative value | `[-3]` → `-3` | Initialising `best = 0` and returning 0 | `best` starts at `-inf`; the root's own candidate `-3 + 0 + 0` is recorded |
| Every value negative | `[-2, -1, -3]` → `-1` | Summing everything, or flooring at 0 | Both arms clamp to 0 at every node, so each node's candidate is just its own value; the maximum of those is the least-bad node |
| Answer avoids the root entirely | `[-10, 9, 20, null, null, 15, 7]` → `42` | Returning the value of the root call instead of `best` | `best` is updated at *every* node, so `15 + 20 + 7` is captured at node 20 and survives the root's smaller candidate |
| A negative node worth crossing | `[2, -1, -1, 9, null, null, 9]` → `18` | Clamping `node.val` as well as the arms, which would cut the path at `-1` | Only the *arms* are clamped; `node.val` is always added, so `9 -> -1 -> 2 -> -1 -> 9` is assembled at the root |
| One arm helps, the other hurts | `[5, -1, 3]` → `8` | Dropping the `max(gain, 0)` clamp and dragging the bad arm in, reporting `5 + (-1) + 3 = 7` | The left gain clamps to 0 while the right stays 3, so the root's candidate is `5 + 0 + 3` |
| The whole answer is one deep leaf | `[2, -100, -100, 9, null, null, 9]` → `9` | Assuming the answer must touch the root, or must be longer than one node | Every node offers its own candidate; the leaf `9` beats the root's `2` and the crossings at `-100` |
| Best path bends at an internal node | `[1, 2, 3, 4, 5, 6, 7]` → `18` | Returning `val + left + right` upward, which reports `28` — a path that forks at the root | The return uses `max(left_gain, right_gain)`; only `best` sees both arms |
| Chain of 3·10⁴ nodes | left-skewed tree at the constraint limit | `RecursionError` — CPython's default limit is 1000 | The recursive version genuinely fails here; raise the limit (with a bigger thread stack) or use the iterative post-order in section 21 |
| Zeros mixed with negatives | `[0, -1, 0]` → `0` | Treating a 0-sum arm as "no path" and mishandling ties | `max(gain, 0)` ties at 0; taking either branch yields the same sum, so the tie is harmless |

---

# 14. Dry Run the Optimal Solution

`root = [-10, 9, 20, null, null, 15, 7]`:

```
      -10
      /  \
     9    20
         /  \
        15    7
```

The DFS is post-order — left child, right child, then the node — so nodes finish in the order
9, 15, 7, 20, −10.

| node | left_gain | right_gain | candidate = val + left + right | `best` after | returned = val + max(arm) |
| ---- | --------: | ---------: | -----------------------------: | -----------: | ------------------------: |
| 9 | 0 | 0 | 9 | 9 | 9 |
| 15 | 0 | 0 | 15 | 15 | 15 |
| 7 | 0 | 0 | 7 | 15 | 7 |
| 20 | max(15,0)=15 | max(7,0)=7 | **42** | **42** | 20 + 15 = 35 |
| −10 | max(9,0)=9 | max(35,0)=35 | −10 + 9 + 35 = 34 | 42 | −10 + 35 = 25 |

Answer `42`. Note the two rows that matter: at node 20 the candidate (42) is far larger than
what is returned (35), and at the root the candidate (34) loses to a value found deeper in the
tree.

The all-negative case, `root = [-2, -1, -3]`:

| node | left_gain | right_gain | candidate | `best` after | returned |
| ---- | --------: | ---------: | --------: | -----------: | -------: |
| −1 | 0 | 0 | −1 | −1 | −1 |
| −3 | 0 | 0 | −3 | −1 | −3 |
| −2 | max(−1,0)=0 | max(−3,0)=0 | −2 | −1 | −2 |

Answer `-1`. Every clamp fires, every candidate is a lone node, and a `best` initialised to 0
would have wrongly returned 0.

---

# 15. How I Would Explain This While Coding

> "The baseline is: a path is decided by its two endpoints, so try every pair — that's O(n²),
> and it recomputes the same subtree sums once per starting node. The fix comes from one
> structural fact: every path has a single highest node, and relative to that node it's a
> downward path on the left, plus the node, plus a downward path on the right. So instead of
> looping over pairs of endpoints I loop over the n possible peaks, which a single DFS already
> does for me.
>
> For that I need one number per node: the best sum of a path that starts there and only goes
> down. That satisfies an easy recurrence — the node's value plus the better of its two
> children's numbers, or nothing if both are negative — so one post-order pass computes them
> all.
>
> Here's the part I want to be explicit about: each node produces **two** different values from
> the same two child numbers. The value I *record* is `node.val + left + right`, because a path
> peaking here can use both arms. The value I *return* is `node.val + max(left, right)`, because
> my parent is going to extend this path upward, and a path can't have three edges at one node.
> If I returned the two-arm version, a tree of all ones would report a fork as if it were a
> path.
>
> Both arms are clamped at zero — a negative arm is worse than no arm — but the node's own value
> is never clamped, and the running answer starts at negative infinity, because an all-negative
> tree has a negative answer."

---

# 16. How I Should Code It in an Interview

1. Write `best = float('-inf')` **before** defining the helper, and put `nonlocal best` on the
   first line of the helper. Saying "negative infinity, because the answer can be negative"
   out loud pre-empts the interviewer's first test case.
2. Name the helper for what it **returns**: `best_downward`, or `gain`. Naming it `dfs` is how
   candidates lose track of which of the two quantities they are holding.
3. Base case `if node is None: return 0` first, so the clamps below never see `None`.
4. Recurse and clamp on the same line: `left_gain = max(best_downward(node.left), 0)`. Doing the
   clamp at the call site keeps the function's own return value a genuine path sum.
5. **Update `best` with both arms, then return with one arm.** Both lines are built from
   `left_gain` and `right_gain`; the only difference is `+` versus `max`. Point at that
   difference while you write it.
6. Finish with `best_downward(root)` on its own line and `return best` after it.

Order-of-operations and shape traps to state explicitly:

> - The clamp applies to the **arms only**. `max(node.val + ..., 0)` is wrong: it lets the
>   algorithm pretend a node it is standing on contributes nothing.
> - `best` is never clamped at 0. That is the difference between this problem and the variant
>   some interviewers ask, where an empty path is allowed.
> - `return best`, not `return best_downward(root)`. The helper returns a *downward* sum from
>   the root, which for `[-10, 9, 20, null, null, 15, 7]` is 25 — a wrong answer that looks
>   plausible.
> - Update `best` **before** returning. Writing `return` first and then trying to update is a
>   dead statement; interviewers notice.

If the interviewer asks about a 30,000-node chain, do not hand-wave. Say: "CPython's default
recursion limit is 1000, so this specific input raises `RecursionError`. I would either raise
the limit and run it on a thread with a larger stack, or convert to the explicit-stack
post-order in section 21." Being able to name the failure mode is worth more than pretending it
does not exist.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
root = [1, 2, 3]
Expected: 6
The happy path where the answer bends at the root and uses both arms. Catches a solution that
only ever considers downward paths (which would report 4).
```

```text
root = [-10, 9, 20, null, null, 15, 7]
Expected: 42
The answer lives in a subtree and excludes the root. Catches `return best_downward(root)`
instead of `return best` (that returns 25).
```

```text
root = [-3]
Expected: -3
Single negative node. Catches `best = 0` initialisation, which returns 0.
```

```text
root = [5, -1, 3]
Expected: 8
Catches a missing `max(gain, 0)` clamp, which forces the -1 arm in and reports 7. Pick this
tree rather than one whose answer is a lone leaf: with `[2, -100, -100, 9, null, null, 9]` the
unclamped version still prints 9, because the leaf's own candidate needs no clamp and wins
anyway. The bug only surfaces when the best path itself has to refuse an arm.
```

```text
root = [1, 2, 3, 4, 5, 6, 7]
Expected: 18   (5 -> 2 -> 1 -> 3 -> 7)
Catches returning the two-arm sum upward: that bug reports 28, a shape that forks at the root
and is not a path at all.
```

```text
root = a left chain of 30000 nodes, all values 1
Expected: 30000
The constraint-limit depth case. Catches the RecursionError the recursive version hits at
CPython's default limit of 1000.
```

---

# 18. Common Interview Mistakes

- **Initialising the running answer at 0.** Silently correct on every LeetCode example that has
  a positive answer, and wrong on `[-3]`. This is the single most common failure here.
- **Returning the branching sum to the parent** (`return node.val + left + right`). It reports
  shapes that fork at a node, which are not paths. On `[1,2,3,4,5,6,7]` it gives 28 instead of
  18. The two-quantities split exists precisely to prevent this.
- **Clamping the node's own value**, e.g. `return max(node.val + max(left, right), 0)` combined
  with treating the return as the answer. Clamping the *return* is defensible if the caller then
  does not clamp again, but clamping `node.val` inside the candidate is not: a path through a
  negative node must pay for that node.
- **Returning the recursion's value instead of the accumulated maximum.** The helper answers a
  different question than the problem does.
- **Forgetting `nonlocal`** (or, in a class-based version, forgetting `self.`), so `best` is
  rebound locally and the outer variable never changes — a Python-specific bug that produces
  `-inf`.
- **Trying to solve it top-down**, passing a running sum downward like a root-to-leaf problem.
  The answer bends, so it cannot be assembled on the way down; this is inherently a post-order
  computation.
- **Ignoring depth.** Claiming O(log n) space without saying "for a balanced tree", or asserting
  the recursion is fine at `n = 3 * 10^4` when the tree may be a chain.
- **Jumping straight to the final ten lines.** This is a Hard problem whose code is tiny; the
  interview signal is entirely in explaining the peak decomposition and the return/record split.

---

# 19. Pattern Recognition

## Main Pattern

**Post-order tree DP with a split between the returned value and the recorded answer** — the
recursion returns "the best *extendable* thing rooted here", while a variable outside the
recursion accumulates "the best *complete* thing centred here".

## What clues should make me think of it?

- The answer may live **anywhere** in the tree, and explicitly need not involve the root.
- The object being optimised **joins two children at a node** — a path that bends, a diameter, a
  pair of branches — while what a parent can consume is only a **single** branch.
- The quantity at a node is expressible from the same quantity at its children (a recurrence),
  with no dependence on anything outside the subtree.
- There is a "you may decline" option in the combination step (`max(..., 0)`), which appears
  exactly when values can be negative.

## When should I NOT use this pattern?

- When the answer really is a property of the root, e.g. maximum depth or root-to-leaf sums —
  plain recursion returning the answer is enough; no external accumulator is needed.
- When a node's value depends on things **outside** its subtree (needing the parent's or a
  sibling's information). Then one post-order pass is not enough and you need rerooting — two
  passes, down and up.
- When the structure you are maximising is allowed to fork — then it is a *subtree* problem, not
  a path problem, and the return value can simply be the full combination.
- When you must also produce the path itself: the skeleton still works, but you must store the
  winning peak and per-node choices, which changes the space to O(n).

## Related pattern

**Diameter of Binary Tree** is the same skeleton with the values replaced by edge counts:
return `1 + max(left, right)`, record `left + right`. It needs no clamp, because path lengths
are never negative — comparing the two problems side by side is the cleanest way to see that
`max(gain, 0)` is entirely a consequence of negative values. **Longest Univalue Path** and
**Longest ZigZag Path** are the same shape with an extra condition on which child may be
extended, and **House Robber III** is the sibling pattern where the recursion returns a *pair*
of values (take / skip) instead of one.

---

# 20. Interview Follow-Ups

**"Return the path itself, not just the sum."**
Keep the same pass, but at each node also remember which arm produced the return value, and
record the peak whenever `best` improves. Reconstruct afterwards by walking down from the stored
peak, following the stored choices in each direction until an arm was clamped away. That turns
space into O(n) because the per-node choices must be stored.

**"The tree is a 30,000-node chain — does your code survive?"**
Not as written. Either raise the limit (`sys.setrecursionlimit(...)`) and run the traversal in a
thread created after `threading.stack_size(...)` was increased — raising the Python limit alone
can still exhaust the C stack — or use the explicit-stack version in section 21, which has no
depth limit at all.

**"What if the empty path were allowed, i.e. the answer may be 0?"**
Initialise `best = 0` instead of `-inf` and change nothing else. Being able to state that the
difference is one token is a good sign that you understood which clamps do what.

**"What if the path must contain at least two nodes?"**
The clamp becomes conditional: at a leaf you can no longer offer the lone node as a candidate,
and at an internal node you must take at least one arm even if it hurts. The clean way is to
have the helper return two numbers per node — best downward path of length ≥ 1 and of length
≥ 2 — and combine accordingly.

**"What if the path may only go downward?"**
Delete the two-arm candidate: the answer becomes the maximum over nodes of `down(x)`, which the
same pass already computes. One line shorter.

**"Generalise to an N-ary tree."**
Compute the clamped gain of every child, then take the **two largest** for the recorded
candidate and the largest for the return value. Tracking the top two in one pass keeps it O(total
children) = O(n).

**"What if node values are updated between queries?"**
That is the dynamic version and it is genuinely harder — the standard tools are heavy-path
decomposition or link-cut trees, giving O(log n) or O(log² n) per update. Worth naming the
technique; not worth attempting on a whiteboard.

---

# 21. Alternative Optimal Approach

**Iterative post-order with an explicit stack.** Same algorithm, same complexity, no recursion
limit — this is the version to reach for when the tree may be a 30,000-node chain.

The only new ingredient is a way to visit a node *after* both its children. The standard trick is
to push each node twice with a flag: the first pop schedules its children, the second pop does
the actual work, by which time both children's `down` values are already stored.

```python
# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

from typing import Optional


class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        best = float('-inf')
        downward = {}  # id(node) -> best sum of a downward path starting there

        stack = [(root, False)]  # (node, have its children been processed?)
        while stack:
            node, children_done = stack.pop()
            if node is None:
                continue
            if not children_done:
                stack.append((node, True))        # revisit after both children
                stack.append((node.left, False))
                stack.append((node.right, False))
                continue

            # Both children are finished, so their entries are already in `downward`.
            # A missing key means the child is None, which contributes 0.
            left_gain = max(downward.get(id(node.left), 0), 0)
            right_gain = max(downward.get(id(node.right), 0), 0)
            best = max(best, node.val + left_gain + right_gain)
            downward[id(node)] = node.val + max(left_gain, right_gain)

        return best
```

- **Time:** O(n) — each node is pushed twice and popped twice, and each `None` slot once, with
  O(1) work per pop plus O(1) expected dict operations.
- **Space:** O(n) — the stack holds O(h) real entries, but `downward` retains an entry for every
  node processed so far, so this version trades the recursive one's O(h) for O(n).

Two details worth knowing: `id(node)` is used as the key because `TreeNode` is hashable by
identity anyway (the node object itself works equally well as a key — `id` just makes the
"identity, not value" intent explicit), and it is safe here only because every node stays alive
for the whole call, so no id can be recycled.

Which to write in an interview: the recursive one, because it is shorter and shows the idea more
clearly. Mention this one when depth comes up.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Post-order tree DP; return one quantity, record another
**Brute Force:** Treat the tree as an undirected graph and DFS from every node, enumerating all
endpoint pairs
**Brute Time:** O(n²) — n traversals of n nodes
**Bottleneck:** The best downward sum of each subtree is recomputed once per starting node, and
the search is indexed by Θ(n²) endpoint pairs instead of n peaks
**Key Insight:** Every path has a unique highest node; relative to it the path is
`left arm + node + right arm`, and each arm may be refused when it is negative
**Optimal Algorithm:** One post-order DFS; `left_gain = max(dfs(left), 0)`,
`right_gain = max(dfs(right), 0)`; record `val + left_gain + right_gain`, return
`val + max(left_gain, right_gain)`
**Optimal Time:** O(n)
**Optimal Space:** O(h) — O(log n) balanced, O(n) for a chain
**Invariant:** The return value is the best strictly-downward sum from that node; `best` is the
best complete path over all peaks processed so far
**Main Edge Case:** All-negative tree (`[-3]` → `-3`) — never initialise `best` at 0
**Main Coding Trap:** Returning `val + left + right` to the parent, which hands a forked shape
upward as if it were a path

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
files, no notebooks. Searching by title, by LeetCode slug (`binary-tree-maximum-path-sum`) and
by normalised filename returned nothing to compare against.

If an implementation shows up later, four things decide whether it is right: (a) is the running
maximum initialised to `-inf` rather than 0, (b) does the recursion return `val + max(arm)`
while recording `val + left + right`, (c) are the clamps applied to the arms only and never to
`node.val`, and (d) does the top-level return hand back the accumulated maximum rather than the
recursion's own value.
