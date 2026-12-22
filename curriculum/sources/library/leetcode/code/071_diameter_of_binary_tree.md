# Diameter of Binary Tree

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/diameter-of-binary-tree
**Topics:** Tree, Depth-First Search, Binary Tree
**Main Pattern:** Post-order DFS that *returns* a composable local measure (depth) while a `nonlocal` accumulator *records* the non-composable global answer (the diameter)
**CSV Position:** 71
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given the root of a binary tree. We must return the length of the longest path that
exists anywhere in the tree, where a path is any sequence of distinct nodes connected by
edges, and its **length is the number of edges on it**.

The details that actually change the code:

- **Edges, not nodes.** A path visiting 4 nodes has length 3. A tree with a single node has
  diameter **0**, not 1. LeetCode spells this out ("represented by the number of edges") and
  it is the single most common wrong answer.
- **The path need not touch the root.** The statement says so explicitly, which is a warning:
  the naive `height(left) + height(right)` computed only at the root is wrong.
- **A path in a tree is not a downward chain.** It can climb up from one node and descend into
  a different subtree. But a `TreeNode` only has `left` and `right` pointers — there is no
  parent pointer — so "walk upwards" is not directly available. Resolving that tension is the
  problem.
- **Node values are irrelevant.** The constraint `-100 <= Node.val <= 100` is never used by any
  correct solution. This is a pure *shape* problem; if you find yourself comparing values, you
  have misread it.
- Constraints: `1 <= number of nodes <= 10^4`. The tree is never empty on LeetCode, but a
  robust function should still handle `None`.

What makes it non-trivial: the definition is stated in terms of pairs of nodes (there are
~n²/2 of them) while the tree only gives you n nodes to work with. The whole exercise is
finding a way to enumerate *paths* by something there are only n of.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the problem, and immediately pin down **edges vs nodes** — this is a definitional
   question, not a design question, and getting it wrong invalidates everything after it.
2. Confirm the tree is an arbitrary binary tree (not a BST, not balanced) and that values do
   not matter.
3. Draw a 5-node example and point at the answer with your finger.
4. Say out loud that a path can bend at its top node, and that a `TreeNode` has no parent
   pointer, so any brute force will need to fake one.

Something you could actually say:

> "So a path here is any chain of nodes joined by edges, and I return how many *edges* it has
> — so a single node scores 0, not 1. Let me take `[1,2,3,4,5]`: 4-2-1-3 is four nodes, three
> edges, so the answer is 3. The awkward part is that a path bends — it goes up from 4 to 2 to
> 1 and then back down to 3 — but the nodes only point downwards. My first instinct is to build
> an adjacency map so I can walk in both directions, then measure the distance from every node
> to every other node. That's O(n²) and it's clearly the baseline, not the answer, but let me
> write it and then find the structure I'm ignoring."

---

# 3. Clarifying Questions

- **Edges or nodes?** The statement says edges; confirm anyway, because interviewers sometimes
  phrase it as "number of nodes on the longest path" and the whole answer shifts by one.
- Can the root be `None`? (Constraints say at least 1 node; agree that `None → 0`.)
- Do you want the length only, or the actual path? (Length here; the path is a natural
  follow-up and needs different bookkeeping.)
- How deep can the tree be — is it balanced? (It is not. A 10⁴-node left chain is a legal
  input, and that directly threatens a recursive solution in Python.)
- May I attach fields to the nodes (cache a depth on each node), or must the tree be left
  untouched?
- Are duplicate values possible? (Yes, and irrelevant — but asking shows you have checked
  whether identity vs value matters.)

**Which constraints decide the algorithm:** `n <= 10^4` means an O(n²) solution is on the order
of 10⁸ elementary steps — far too slow in Python, so the target is O(n). The same bound is
also a *depth* bound: the tree can be a chain of 10⁴ nodes, so a recursive solution needs
10⁴ stack frames while CPython's default recursion limit is 1000. That single fact is the
reason section 21 exists. The value range is a red herring; there is no arithmetic on values
anywhere in a correct solution.

---

# 4. What Should I Notice?

### "the longest path between any two nodes … may or may not pass through the root"

That clause is the problem telling you where people go wrong. It rules out the one-line answer
`height(root.left) + height(root.right)` and forces you to consider every node as a potential
"top" of the path.

### Every simple path in a tree has exactly one highest node

This is the structural fact that makes the problem tractable. Take any path `u … v`. Because a
tree has no cycles, the path is unique, and it is exactly "u up to LCA(u, v), then down to v".
The LCA is the unique node on the path that is an ancestor of both endpoints — every other node
on the path lies strictly below it.

So the set of all paths can be **partitioned by their top node**. Instead of choosing two
endpoints (about n²/2 choices) I choose the bend point (n choices), and for each one ask what
the best path bending there looks like.

### Once the top is fixed, the two halves are independent

A path topped at `v` goes down into `v`'s left subtree and down into `v`'s right subtree. Those
two subtrees share no nodes, so the two halves cannot interfere: I maximise each side
independently and add. There is no combinatorial coupling to worry about — that independence is
what turns a global optimisation into a local one.

### The measure I need on each side is "how far down can I get?"

Not "what's the best path in that subtree" — that is a *different* quantity, and confusing the
two is the main conceptual error here. From `v`, the left half of the path must start by
stepping into `v.left`, so what I need is the longest *downward* chain starting at `v.left`.

### "number of edges" is stated separately from "path"

The problem defines length in its own sentence. That is a deliberate signal that the off-by-one
is the trap. Single node → 0.

### n up to 10⁴ with no balance guarantee

Both an asymptotic constraint (need O(n)) and a stack constraint (a chain is 10⁴ deep).

---

# 5. Brute-Force Approach

## Intuition

The definition literally says "between any two nodes", so compute the distance between every
pair of nodes and take the maximum. The obstacle is that a path may go upwards and the tree
gives no upward pointers, so first convert the tree into an ordinary undirected graph: one
traversal, and for every parent/child edge record both directions. After that, the distance
from a fixed source to everything else is a plain BFS, because every edge has weight 1.

## Algorithm

1. If the root is `None`, return 0.
2. Traverse the tree once, building `neighbours: node -> list of adjacent nodes`, adding both
   `parent -> child` and `child -> parent` for every edge.
3. For each node `source` in the graph:
   1. BFS from `source`, recording the distance to every reachable node.
   2. Track the largest distance seen anywhere.
4. Return that maximum.

## Python Code

```python
from collections import deque
from typing import Optional


# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right


class BruteForce:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0

        # Turn the tree into an undirected graph so a path can also go upwards.
        neighbours = {}
        stack = [root]
        while stack:
            node = stack.pop()
            neighbours.setdefault(node, [])
            for child in (node.left, node.right):
                if child is not None:
                    neighbours[node].append(child)
                    neighbours.setdefault(child, []).append(node)
                    stack.append(child)

        best = 0
        for source in neighbours:
            distance = {source: 0}
            queue = deque([source])
            while queue:
                node = queue.popleft()
                for nxt in neighbours[node]:
                    if nxt not in distance:
                        distance[nxt] = distance[node] + 1
                        best = max(best, distance[nxt])
                        queue.append(nxt)
        return best
```

## Time Complexity

Building the adjacency map is one pass over the tree: n nodes, n − 1 edges, each recorded
twice, so **O(n)**.

A single BFS enqueues each node at most once and, for each dequeued node, scans its adjacency
list. The sum of adjacency-list lengths is 2(n − 1), so one BFS is **O(n)**. We run one BFS per
node, giving **O(n²)** overall — about 10⁸ steps at n = 10⁴, with Python's per-operation
constant on top. That is seconds to minutes, not milliseconds.

## Space Complexity

**O(n)**: the adjacency map holds 2(n − 1) entries, and each BFS allocates a `distance` dict and
a queue of size O(n) which is released before the next source. There is no recursion.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is concrete: **all n breadth-first searches walk the same n − 1 edges.** The
tree's shape never changes between them, yet each BFS rediscovers it from scratch and then
throws away everything it learned. On top of that, every pair's distance is computed twice —
once from each endpoint — and we only ever wanted a single maximum, so more than half of even
the *useful* work is redundant.

There is also a deeper waste that the code hides: it treats the tree as an unstructured graph.
A general graph really does need something like all-pairs BFS to find a diameter. A tree does
not, because of the "unique highest node" property from section 4 — which this algorithm never
uses.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Three layers of it:

1. **The traversal itself**, n times over the same edges.
2. **Each distance, twice** (source u to target v, and again v to u).
3. Most importantly, **the enumeration is over the wrong objects.** We are enumerating pairs of
   endpoints, of which there are n(n − 1)/2, when the answer is determined by something there
   are only n of.

## What information do I wish I had?

There are two wishes here, and the second only becomes visible after the first is granted.
Working through them in order is exactly the reasoning an interviewer wants to hear.

**Wish 1: "I wish I could enumerate paths by something cheaper than their endpoints."**

Granted by the observation in section 4: every path has a unique highest node. Fix a node `v`
and ask for the best path whose bend is at `v`. That path either

- has `v` as one endpoint and runs straight down one side, or
- passes through `v` with one endpoint in the left subtree and one in the right.

Both cases collapse into one formula if I define, for any node `x`,

> `depth(x)` = the number of nodes on the longest downward chain that starts at `x`,
> with `depth(None) = 0`.

Then the best path bending at `v` has length **`depth(v.left) + depth(v.right)` edges**, and the
first case is just the second with one side contributing 0.

**Why that expression counts edges correctly** — this is where the off-by-one lives, so it is
worth being slow about. Suppose the longest downward chain from `v.left` is
`v.left → a → b → c`, i.e. 4 nodes, so `depth(v.left) = 4`. The corresponding piece of the path
starting at `v` is `v → v.left → a → b → c`, which has **4 edges**. In general, stepping from
`v` down through a chain of `k` nodes uses exactly `k` edges: one edge per node you land on.
So `depth(v.left)` *is* the edge count of the left half, and `depth(v.right)` the edge count of
the right half, and the total is their sum with **no `+1` anywhere**. The `+1` belongs only in
the definition of `depth` itself (`1 + max(...)`, counting `x` itself), never in the
accumulator. Sanity check with a single node: both sides are `None`, so `0 + 0 = 0`. Correct.

That reasoning gives an immediately implementable improvement:

```python
class BruteForceByTopNode:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        def height(node: Optional[TreeNode]) -> int:
            if node is None:
                return 0
            return 1 + max(height(node.left), height(node.right))

        best = 0

        def visit(node: Optional[TreeNode]) -> None:
            nonlocal best
            if node is None:
                return
            best = max(best, height(node.left) + height(node.right))
            visit(node.left)
            visit(node.right)

        visit(root)
        return best
```

This is correct, and it is a real conceptual advance — but it is still **O(n²)**. `height(x)`
walks all of `x`'s subtree, and we call it once per node. Summed over the tree, the cost is
Σ over nodes of (size of that node's subtree), which equals Σ over nodes of (its depth + 1).
For a chain that is 1 + 2 + … + n = Θ(n²); for a perfectly balanced tree it is Θ(n log n).
Every node is re-measured once for each of its ancestors.

**Wish 2: "When I am standing at `v`, I wish both children's depths were already computed."**

That is not a wish for a data structure at all — it is a wish about *ordering*. And recursion
already provides exactly that ordering: in

```python
left = depth(node.left)
right = depth(node.right)
```

both recursive calls have fully returned before the next line of `node`'s own body runs. That
is a **post-order** traversal, and it means each node's depth can be built in O(1) from values
that are already sitting in local variables. Each depth is computed exactly once instead of
once per ancestor.

## What data structure or technique provides that?

A single post-order DFS, plus one extra cell of state. The subtle part is *why* an extra cell is
needed at all, and it comes down to a mismatch between two quantities:

- The parent needs its children's **depth** in order to compute its own depth. Depth
  *composes*: `depth(v) = 1 + max(depth(left), depth(right))`.
- The answer we actually want is the **maximum over all nodes** of `left + right`. That value
  does *not* help the parent compute anything — the parent cannot build its own depth out of
  its children's diameters.

So there are two different currencies flowing through the same recursion. The return channel is
already spoken for by `depth`. The diameter is therefore accumulated on the side, in a
`nonlocal` variable that every call can raise but nobody reads until the end.

**Why not return both?** You genuinely can:

```python
# legal, but strictly more bookkeeping
def solve(node):
    if node is None:
        return 0, 0          # (depth, best diameter in this subtree)
    ld, lb = solve(node.left)
    rd, rb = solve(node.right)
    return 1 + max(ld, rd), max(lb, rb, ld + rd)
```

It is correct and some people prefer it. But notice what it costs: the second component is a
running maximum being *manually re-folded at every level* — you must remember to include `lb`
and `rb` in that `max`, and forgetting either one is a silent bug that still returns a
plausible-looking number (you would get "the best path bending at the root of each subtree"
rather than the true best below). The `nonlocal` version performs the same fold, once per node,
with no opportunity to drop a term. It is redundant to thread the maximum through the return
values when a single shared cell holds it: the recursion visits every node exactly once either
way, so both do n comparisons; only one of them can be got wrong.

Rule of thumb worth remembering: **return the value the parent needs; record the value the
answer needs.** They are the same quantity in "height of tree", and different quantities here.

## What complexity does that remove?

It removes the repeated subtree traversals entirely. Every node's `depth` is computed once from
its children's already-computed depths — O(1) of work per node on top of the recursion itself.

- Time: **O(n²) → O(n)**.
- Space: **O(n) → O(h)** where `h` is the tree's height, since the only storage is the call
  stack. That is O(log n) for a balanced tree and O(n) for a chain — better than the brute
  force in the good case, no worse in the bad one.

---

# 7. Optimal Approach

## Core Idea

Run one post-order DFS. Each call returns the depth of the subtree rooted at that node (in
nodes). Before returning, the call also evaluates `left + right` — the length in edges of the
best path bending at this node — and raises a shared `best` if that is a new maximum. After the
traversal, `best` is the diameter.

## Why This Works

Two halves of an argument, both needed:

- **Every value we consider is achievable.** For any node `v`, take the deepest downward chain
  in the left subtree and the deepest in the right. They live in disjoint subtrees, so joining
  them through `v` produces a genuine simple path with no repeated node, of length
  `depth(v.left) + depth(v.right)` edges. So `best` is never an over-estimate.
- **Every path is considered.** Any path has a unique highest node `v` (section 4). Its two
  halves are downward chains starting at `v.left` and `v.right` (one may be empty), so its
  length is at most `depth(v.left) + depth(v.right)` — the value we test when the recursion
  reaches `v`. Since the recursion reaches every node, no path escapes. So `best` is never an
  under-estimate.

Together: `best` equals the maximum path length exactly.

## Invariant

**When the call `depth(node)` returns, two things hold:**

1. Its return value is the number of nodes on the longest downward chain starting at `node`
   (0 when `node is None`).
2. `best` is at least the length, in edges, of the longest path whose highest node lies inside
   `node`'s subtree — and `best` was never set to any value not achieved by a real path.

Applying (2) to the outermost call, `best` is exactly the diameter of the whole tree.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `best = 0`. It stores a length in **edges**, so 0 is the correct starting value —
   it is the answer for a one-node tree, and no path can be shorter.
2. Define a helper `depth(node)` returning an `int`, and declare `nonlocal best` inside it.
3. If `node is None`, return 0. This is the base case that makes a missing child contribute
   nothing to either the sum or the max.
4. Recurse once into the left child and store the result in `left`.
5. Recurse once into the right child and store the result in `right`.
   (Two calls total per node — see section 16 for what happens if you inline them.)
6. Update `best = max(best, left + right)`. Do this *after* both recursive calls and *before*
   the return.
7. Return `1 + max(left, right)` — the `+1` accounts for `node` itself joining whichever side
   is deeper.
8. Call `depth(root)` for its side effect, discard the returned value, and return `best`.

---

# 9. Optimal Python Solution

```python
from typing import Optional


# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right


class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        best = 0  # longest path found so far, counted in EDGES

        def depth(node: Optional[TreeNode]) -> int:
            """Nodes on the longest downward chain starting at `node`.

            That count is also the number of edges from `node`'s parent
            down through `node`, which is why it can be added directly.
            """
            nonlocal best
            if node is None:
                return 0

            left = depth(node.left)
            right = depth(node.right)

            # Best path whose highest point is `node`: go as deep as possible
            # left, then as deep as possible right. left + right edges.
            best = max(best, left + right)

            return 1 + max(left, right)

        depth(root)
        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** `depth` is invoked exactly once per node and once per empty child slot. A binary tree
with n nodes has n + 1 empty slots (each of the n nodes has 2 slots, n − 1 of which are filled
by non-root nodes: 2n − (n − 1) = n + 1), so there are exactly **2n + 1 calls**. Each call does
a `None` test, two comparisons, one addition and one assignment outside of the recursion — a
constant amount of work. Total: Θ(n) with a small constant. At n = 10⁴ this is about 20 001
calls, microseconds of work.

## Space Complexity

**O(h)** auxiliary, where `h` is the height of the tree, for the recursion stack. No dictionary,
no queue, no output list. Concretely:

- balanced tree → h = Θ(log n) → ~14 frames at n = 10⁴;
- degenerate chain → h = n → **10 000 frames**, which exceeds CPython's default recursion
  limit of 1000 and raises `RecursionError`. LeetCode raises the limit for you, so this passes
  the judge; a production caller would not. This is measured, not assumed — the verification
  script asserts that a 10 000-deep chain does raise at the default limit and that the
  iterative version in section 21 does not.

---

# 11. Why Is This Optimal?

**In time, yes, with a defensible lower bound.** Suppose an algorithm never follows the pointer
to some node `x`. An adversary can then replace `x` with the root of an arbitrarily long chain;
the tree the algorithm inspected is unchanged, but the diameter is now different. So every node
must be reached, giving an **Ω(n) lower bound** on any correct algorithm. This solution is O(n)
and touches every node exactly once, so it is optimal up to constant factors, and the constant
is already 1 visit per node.

**In space, no — and it is worth being honest about that.** O(h) is not a lower bound: the brute
force needs O(n) but a Morris-style threaded traversal can achieve O(1) auxiliary space by
temporarily rewiring null pointers. That version mutates the tree during the traversal, is
fiddly to get right for post-order, and is not what any interviewer is asking for here. The
accurate statement is: **this is the standard interview-optimal solution**, optimal in time,
with O(h) stack that section 21 converts into O(n) explicit heap storage when the recursion
depth is the binding constraint.

---

# 12. Correctness Reasoning

**Claim A — `depth` is correct.** By induction on subtree size. If `node is None` the longest
downward chain has 0 nodes; we return 0. Otherwise, by the induction hypothesis `left` and
`right` are the longest downward chain lengths from the two children. Any downward chain from
`node` consists of `node` plus a downward chain from one of its children (or nothing), so the
longest has `1 + max(left, right)` nodes, which is what we return.

**Claim B — the diameter equals `max over v of depth(v.left) + depth(v.right)`.**
*(≤)* Let P be any simple path and `v` its unique highest node; every other node of P is a
strict descendant of `v`. P visits `v` exactly once, so deleting `v` leaves at most two pieces,
and each piece attaches to `v` through one child edge. Two pieces cannot use the *same* child
edge — that would make P pass through that child twice, which a simple path cannot do. So there
is at most one piece per child, and each piece is a downward chain starting at that child, of at
most `depth(v.left)` and `depth(v.right)` edges respectively. P's length is at most their sum.
*(≥)* For any `v`, concatenating the deepest chain in the left subtree, `v`, and the deepest
chain in the right subtree yields a real path: the two chains are in disjoint node sets, so no
node repeats. Its edge count is exactly `depth(v.left) + depth(v.right)`.

**Claim C — the algorithm evaluates that maximum.** `depth` is called once per node, and each
call performs `best = max(best, left + right)` with `left`/`right` correct by Claim A. So `best`
ends as the maximum over all `v` of the Claim-B expression, which by Claim B is the diameter.

**Skipping `None` is safe.** A missing child contributes `depth = 0`, which is both the correct
chain length and the correct edge contribution — a side that does not exist adds no edges.

**Termination.** Each recursive call is on a strictly smaller subtree, and the recursion bottoms
out at `None`. The tree is acyclic, so no node is revisited.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single node | `[1]` | Counting nodes not edges: `left + right + 1` returns 1 | `left = right = 0`, so `best = 0` and we return 0 |
| Two nodes | `[1,2]` | Assuming both children exist, or `None` dereference | `depth(None)` returns 0, so `best = 0 + 1 = 1` |
| Longest path avoids the root | root with a single child that has two long chains under it | Computing `left + right` only at the root (answer too small) | `best` is updated at *every* node, so the bend point is found wherever it is |
| Fully skewed tree, 10⁴ deep | left chain of 10 000 nodes | `RecursionError` at CPython's default limit of 1000 | Algorithm is correct (answer 9999) but needs a raised limit, or the iterative version in section 21 |
| Deep on one side, bushy on the other | 20-node left chain, perfect right subtree | Overwriting `best` instead of taking a max, so a later small node wipes the answer | `best = max(best, …)` never decreases |
| Node with exactly one child | `[1,2,null,3,null,4]` | Special-casing "both children present" and mishandling spines | One code path: the missing side contributes 0 |
| Duplicate / negative values | all nodes `-100` | Comparing values instead of shapes | Values are never read |
| Confusing the two return channels | any tree | `return depth(root)` gives the *height*, not the diameter | We call `depth(root)` for its side effect and return `best` |

---

# 14. Dry Run the Optimal Solution

**Example 1: `root = [1,2,3,4,5]`** — node 1 with children 2 and 3; node 2 with children 4 and 5.
Post-order means calls return in the order 4, 5, 2, 3, 1.

| call | `left` | `right` | `left + right` | `best` after | returns `1 + max` |
| ---- | -----: | ------: | -------------: | -----------: | ----------------: |
| `depth(4)` | 0 | 0 | 0 | 0 | 1 |
| `depth(5)` | 0 | 0 | 0 | 0 | 1 |
| `depth(2)` | 1 | 1 | 2 | **2** | 2 |
| `depth(3)` | 0 | 0 | 0 | 2 | 1 |
| `depth(1)` | 2 | 1 | 3 | **3** | 3 |

Return `best = 3`, matching the path 4-2-1-3. Note the returned value of the last call is also
3 here by coincidence — that coincidence is exactly what makes `return depth(root)` look right
on this example and wrong on the next one.

**A case where the answer does not pass through the root:**

```
      1
     /
    2
   / \
  3   5
 /     \
4       6
```

| call | `left` | `right` | `left + right` | `best` after | returns `1 + max` |
| ---- | -----: | ------: | -------------: | -----------: | ----------------: |
| `depth(4)` | 0 | 0 | 0 | 0 | 1 |
| `depth(3)` | 1 | 0 | 1 | 1 | 2 |
| `depth(6)` | 0 | 0 | 0 | 1 | 1 |
| `depth(5)` | 0 | 1 | 1 | 1 | 2 |
| `depth(2)` | 2 | 2 | 4 | **4** | 3 |
| `depth(1)` | 3 | 0 | 3 | 4 | 4 |

Return 4 (the path 4-3-2-5-6). The maximum was set at node 2, and the root's own value of 3 did
not beat it. `depth(root)` would have returned 4 too — but for the wrong reason, and on
`[1,2,3,4,5]` above it returns 3 while on a 5-node left chain it returns 5 against a true
answer of 4.

---

# 15. How I Would Explain This While Coding

> "The definition is about pairs of nodes, but I don't want to enumerate pairs. The fact I'll
> lean on is that every path in a tree bends at exactly one node — its highest node — so I can
> enumerate bend points instead, which is n choices rather than n². For a fixed bend point,
> the best path goes as deep as it can into the left subtree and as deep as it can into the
> right, and those are independent because the subtrees are disjoint.
>
> So I need one number per node: how far down can I get from here. I'll write `depth`, which
> returns the number of nodes on the longest downward chain, with `None` returning 0. The neat
> part is that if the left subtree's deepest chain has 4 nodes, then walking from me into it
> uses 4 edges — the node count below me equals the edge count from me. That's why the diameter
> at a node is just `left + right` with no plus one; the plus one only appears in `depth`'s own
> return, where I'm counting myself.
>
> Now, the recursion can only hand one value back to the parent, and the parent needs `depth`,
> not the diameter — it can't build its own depth out of its children's diameters. So the
> diameter goes in a `nonlocal` running maximum that every call bumps on its way out. One pass,
> every node visited once, O(n) time and O(height) stack. And I'll call `depth(root)` but return
> `best`, not what `depth` gave me — that would be the height."

---

# 16. How I Should Code It in an Interview

1. Declare `best = 0` in the outer method, and say out loud that it is measured in edges.
2. Define `depth(node)` with a docstring or a spoken sentence stating its contract precisely:
   *number of nodes on the longest downward chain*. Ambiguity here is what produces the
   off-by-one.
3. `nonlocal best` on the first line of the helper. Forgetting it makes Python treat `best` as
   local and raise `UnboundLocalError` on the first `max` — a loud failure, which is good, but
   under interview pressure people stare at it. Write it first.
4. `if node is None: return 0` before anything else.
5. **Call the recursion exactly once per child and store the results in named locals.**

Order-of-operations traps to call out explicitly:

> **Do not inline the recursive calls.** Writing
> `best = max(best, depth(node.left) + depth(node.right))` and then
> `return 1 + max(depth(node.left), depth(node.right))` makes **four** recursive calls per node.
> That is not a constant-factor problem — it turns the running time into Θ(2^h), which is
> exponential on a chain. Two calls, two variables, then use the variables twice each.

> **Update `best` before you return, not after.** Anything written after a `return` statement
> never runs. Physically place the `best = max(...)` line above the `return`.

> **The `+1` goes in the return, never in the accumulator.** `left + right` is the diameter
> contribution; `1 + max(left, right)` is the depth. Mixing them gives you node counts instead
> of edge counts, and the single-node test catches it immediately.

> **`best = max(best, ...)`, not `best = ...`.** The last node visited is not the best node.

> **Return `best`, not `depth(root)`.** The final call returns the tree's height. On a left
> chain of 5 nodes that is 5 against a correct answer of 4 — and on the LeetCode sample it
> happens to be right, so you will not notice unless you test a chain.

6. Finish with `depth(root)` on its own line, then `return best`. Two separate statements makes
   the intent obvious.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
root = [1,2,3,4,5]
Expected: 3
The official example. Catches a reversed or missing max, and confirms the path 4-2-1-3 is
found through the root.
```

```text
root = [1]
Expected: 0
The edge-vs-node off-by-one. Any `+1` in the accumulator returns 1 here.
```

```text
root = [1,2]
Expected: 1
One child missing. Catches a `None` dereference and confirms depth(None) = 0 feeds the sum
correctly.
```

```text
root = a left chain of 5 nodes  (1 -> 2 -> 3 -> 4 -> 5)
Expected: 4
Catches `return depth(root)` instead of `return best` — the height is 5, the diameter is 4.
```

```text
root = 1 with only a left child 2; 2 has a 3-node chain on each side
      (so the longest path is 4-3-2-5-6)
Expected: 4
The bend is at node 2, not the root. Catches computing left+right only at the root, which
would report 3.
```

---

# 18. Common Interview Mistakes

- **Counting nodes instead of edges.** Writing `best = max(best, left + right + 1)`. Every
  answer comes out one too large; the single-node case exposes it instantly.
- **Returning `depth(root)`.** The recursion's return value is the height. It coincides with the
  diameter on some inputs (including one of the official examples), which is what makes this bug
  survive casual testing.
- **Only measuring at the root.** `height(root.left) + height(root.right)` is the answer only
  when the longest path happens to bend at the root. The problem statement warns about this in
  so many words.
- **Calling the recursion more than once per child**, turning an O(n) algorithm into an
  exponential one while the code still looks correct.
- **Forgetting `nonlocal`.** In Python, assigning to `best` inside the helper without it creates
  a fresh local and raises `UnboundLocalError`.
- **Trying to make the return value do both jobs**, e.g. `return 1 + max(left_diameter,
  right_diameter)`. Depth and diameter are different quantities; if you return a tuple, return
  both explicitly and remember to fold the children's maxima into the new one.
- **Claiming O(log n) space.** The tree is not guaranteed balanced. Say "O(h), which is O(n) in
  the worst case".
- **Reading node values.** Nothing in this problem depends on them.
- **Ignoring recursion depth.** With n up to 10⁴ and no balance guarantee, "this recurses" is a
  real engineering caveat worth mentioning even though LeetCode's harness hides it.

---

# 19. Pattern Recognition

## Main Pattern

**Post-order DFS with a side accumulator** — return the composable local measure the parent
needs; record the non-composable global answer in a `nonlocal` cell.

## What clues should make me think of it?

- The answer is a **maximum (or minimum) over all nodes** of some quantity, and that quantity
  is computed from a node's children.
- The quantity the *answer* wants at a node (`left + right`) is **not** the quantity the
  *parent* wants from that node (`1 + max(left, right)`). Whenever those two differ, you need
  two channels: one return value, one accumulator.
- The object being optimised (here, a path) can be **decomposed by a canonical anchor point** —
  its top node, its leftmost element, its minimum — so that a global search becomes a local
  one repeated everywhere.

## When should I NOT use this pattern?

- When the parent genuinely needs the child's *answer*, e.g. "height of the tree" or "sum of
  all node values". Then a plain return with no accumulator is enough, and adding a `nonlocal`
  is noise.
- When the structure has cycles. The "unique highest node" argument is a property of trees. In
  a general graph, the diameter needs BFS from every vertex (O(V·E)) — the brute force in
  section 5 is genuinely the right algorithm there.
- When the "path" may branch or reuse edges (e.g. Steiner-tree-flavoured problems). The
  decomposition into two independent downward chains fails.

## Related pattern

**Binary Tree Maximum Path Sum (LeetCode 124)** is the same skeleton with values: return
`node.val + max(0, left, right)` — the clamp at 0 is the extra idea, because a negative branch
should be dropped rather than joined — while accumulating `node.val + max(left, 0) +
max(right, 0)`. If you can write 543, you can write 124 by changing what "depth" means.
**Longest Univalue Path (687)** adds a predicate on which edges may be used.
**House Robber III** (problem 060 in this list) is the tuple-returning cousin, where the parent
really does need two different answers from each child. And **Lowest Common Ancestor**
(problem 048) uses the same post-order shape to return a *witness node* instead of a number.

---

# 20. Interview Follow-Ups

**"Return the actual path, not just its length."**
Two options. Either remember, at each node, which child gave the deeper chain, plus the node
where `best` was last raised; then walk down from that node on both sides following the stored
choices. Or use the classic tree trick: BFS from any node to find the farthest node `u`, then
BFS from `u` to find the farthest node `v` — `u…v` is a diameter path, and BFS's parent map
reconstructs it. The two-BFS method is O(n) but needs the undirected adjacency map from section
5, so it costs an extra pass and O(n) memory.

**"Why does the two-BFS trick work on trees but not on graphs?"**
Because in a tree the farthest node from *any* start is provably an endpoint of some diameter.
That proof relies on unique paths, and it collapses as soon as there is a cycle. For a general
graph you are back to all-pairs shortest paths.

**"What if it is an n-ary tree?"**
Same idea, but instead of exactly `left` and `right`, track the **two largest** child depths
seen while looping over the children: `best = max(best, largest + second_largest)`, return
`1 + largest`. Initialise both to 0 so a leaf and a single-child node both work.

**"What if edges have weights?"**
`depth(v) = max over children c of (weight(v, c) + depth(c))`, and `best = max(best, top two
such values summed)`. If weights can be negative, clamp each branch at 0 exactly as in problem
124, because a negative branch is better left out.

**"The tree is 10⁴ deep and I cannot raise the recursion limit."**
Section 21.

**"Node values matter now: longest path where all values are equal."**
That is problem 687 — a child's chain only extends yours if `child.val == node.val`, so guard
each branch before adding it.

---

# 21. Alternative Optimal Approach

**Iterative post-order with an explicit stack**, for when the recursion depth is the binding
constraint.

The observation that makes it short: a root → right → left pre-order, **reversed**, places every
node after both of its children. That is the only property of post-order the algorithm actually
uses, so there is no need for the usual two-stack or visited-flag machinery.

```python
from typing import Optional


class SolutionIterative:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0

        # Root -> right -> left pre-order; reversing it puts every node
        # after both of its children, which is all post-order buys us.
        order = []
        stack = [root]
        while stack:
            node = stack.pop()
            order.append(node)
            if node.left is not None:
                stack.append(node.left)
            if node.right is not None:
                stack.append(node.right)

        depth = {None: 0}
        best = 0
        for node in reversed(order):
            left = depth[node.left]
            right = depth[node.right]
            best = max(best, left + right)
            depth[node] = 1 + max(left, right)
        return best
```

- Time: **O(n)** — two passes, each touching every node once, with O(1) dict work per node.
- Space: **O(n)** — the `order` list holds all n nodes and `depth` holds n + 1 entries. This is
  *worse* than the recursive version's O(h) on a balanced tree, and the same on a chain.
- The `{None: 0}` seed removes every `if child is not None` check from the second loop.
- Nodes are used as dict keys, which works because `TreeNode` has no `__eq__`/`__hash__`
  override, so hashing falls back to object identity — exactly what we want.

The trade is explicit: you pay O(n) heap memory and a second pass to avoid 10 000 stack frames.
Prefer the recursive version in an interview; reach for this one when you are told the tree can
be pathologically deep, or when you are writing library code that must not blow the stack.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Post-order DFS; return depth, accumulate diameter in a `nonlocal`
**Brute Force:** Build an undirected adjacency map, BFS from every node, take the largest distance
**Brute Time:** O(n²) — n BFS runs over the same n − 1 edges
**Bottleneck:** Enumerating n²/2 endpoint pairs, and re-walking the whole tree for each one
**Key Insight:** Every path bends at exactly one node, so enumerate bend points (n of them); the
best path bending at `v` has `depth(v.left) + depth(v.right)` **edges**
**Optimal Algorithm:** One DFS; `left, right = depth(children)`;
`best = max(best, left + right)`; `return 1 + max(left, right)`
**Optimal Time:** O(n) — exactly 2n + 1 calls
**Optimal Space:** O(h) stack; O(n) for a degenerate chain
**Invariant:** When `depth(node)` returns, it equals the node count of the longest downward
chain from `node`, and `best` covers every path bending inside that subtree
**Main Edge Case:** Single node → 0 (edges, not nodes); and a path that never touches the root
**Main Coding Trap:** `+1` belongs only in the return, never in `left + right`; and return
`best`, not `depth(root)`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`
implementations, no notebooks. Searching by title, by the LeetCode slug
(`diameter-of-binary-tree`), by problem number and by normalised filename returned nothing.

If an implementation appears here later, the three things to check it against are: (a) does it
count **edges** — verify with a single-node tree returning 0, not 1; (b) does it take the
maximum at *every* node rather than only at the root — verify with a tree whose longest path
skips the root; and (c) does each call recurse exactly twice, once per child, rather than
inlining `depth(node.left)` in two places and quietly becoming exponential.
