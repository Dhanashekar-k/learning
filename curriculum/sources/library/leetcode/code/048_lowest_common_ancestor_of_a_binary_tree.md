# Lowest Common Ancestor of a Binary Tree

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree
**Topics:** Tree, Depth-First Search, Binary Tree, Binary Lifting, Lowest Common Ancestor
**Main Pattern:** Post-order DFS returning a witness node (single-pass bottom-up LCA)
**CSV Position:** 48
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given the root of a binary tree and **two node references** `p` and `q` that live in that
tree. Return the lowest (deepest) node that has both of them as descendants, where — and this is
the clause that decides half the edge cases — **a node counts as a descendant of itself**.

The details that shape the algorithm:

- **It is a plain binary tree, not a binary search tree.** There is no ordering between a node's
  value and its children's values, so you cannot look at `p.val` and decide "go left". That
  single sentence is the difference between this problem and LeetCode 235 (the BST version),
  where an `O(h)` walk down from the root solves it without any search at all.
- **There are no parent pointers.** Every `TreeNode` has `val`, `left`, `right` — nothing
  upward. So "walk up from `p` and from `q` until the paths meet", which is how you would do it
  on paper, is not directly available. We can only move downward from the root.
- **`p` and `q` are guaranteed to exist in the tree**, and `p != q`. This guarantee is doing
  much more work than it looks like it is — section 12 shows that the short solution cannot
  distinguish "I found both" from "I found only one", and this guarantee is exactly what makes
  that indistinguishability harmless.
- **A node can be its own ancestor.** In example 2, `p = 5` and `q = 4` where 4 sits under 5,
  and the answer is 5 itself. Any solution that only reports *strict* ancestors fails here.
- **We are handed node objects, not values.** Values happen to be unique, so comparing `.val`
  would also work — but comparing identity (`is`) is what the API actually gives us, and it
  keeps working if the "unique values" promise is ever dropped.
- Constraints: `2 <= n <= 10^5`, values in `[-10^9, 10^9]`, all values unique.

What makes it hard: the natural formulation of the answer ("the deepest node whose subtree
contains both") is a statement about *subtrees*, which is bottom-up information, while the only
movement available is top-down. Bridging that gap is the entire problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the definition, and stress the self-ancestor clause, since it is the part people
   silently drop.
2. Confirm the two facts that change the code: not a BST, and both nodes are guaranteed present.
3. Draw a five-node tree and point at the answer in two configurations — split across subtrees,
   and one node above the other.
4. Give a correct baseline straight from the definition, then attack its cost.

Something you could actually say:

> "So I need the deepest node that has both `p` and `q` somewhere below it, and 'below' includes
> the node itself — so if `p` is `q`'s ancestor, the answer is `p`. It's a general binary tree,
> so I can't use value comparisons to pick a direction the way I could in a BST, and there are
> no parent pointers, so I can't walk upward either.
>
> The definition itself gives me a correct algorithm: for every node, check whether its subtree
> contains `p` and whether it contains `q`, and keep the deepest one where both are true. That's
> right by construction, but each containment check is a full subtree scan, so on a
> chain-shaped tree it's quadratic — around 5 × 10⁹ node visits per scan, and two scans per
> node, at n = 10^5.
>
> The fix I want is to compute 'is `p` below me' for every node in a single bottom-up pass
> instead of re-scanning, and post-order DFS is exactly the traversal where a node's children
> have already reported before the node has to answer."

---

# 3. Clarifying Questions

Questions that are genuinely open here:

- **Are `p` and `q` guaranteed to be in the tree?** (Here: yes. If not, the standard solution
  needs an extra "did I actually see both?" check — it would otherwise return `p` when `q` is
  absent.)
- **Is a node considered a descendant of itself?** (Here: yes, and it changes example 2's answer.)
- **Do nodes have parent pointers?** (Here: no. If they did, this becomes the much easier
  "intersection of two linked lists" problem — see section 20.)
- **Are the values unique, and may I compare by value or must I compare by reference?**
  (Unique here, so both work; I will use identity.)
- **Will this be called many times on the same tree?** (Decides everything: one query wants a
  single `O(n)` pass, many queries want `O(n log n)` preprocessing and `O(log n)` per query.)
- **How deep can the tree be?** (Not a theory question — it decides whether recursion is safe in
  Python.)

Do **not** ask whether it is a BST. The title says "Binary Tree", and asking suggests you are
hoping for the easier variant.

**Which constraints actually decide the algorithm:** `n <= 10^5` rules out the `O(n·h)` baseline
— a degenerate chain makes that `~10^10` node visits — and leaves `O(n)` per query as the target.
The `10^5` bound also has a second, very practical consequence that has nothing to do with
asymptotics: **a skewed tree gives a recursion depth of 10^5, and Python's default recursion
limit is 1000.** I measured it — a 3000-node left chain with both targets near the bottom raises
`RecursionError` on the default settings, while `sys.setrecursionlimit(300000)` plus a large
thread stack handles the full 10^5 chain. The value range `[-10^9, 10^9]` is a red herring:
nothing in this algorithm looks at values at all.

---

# 4. What Should I Notice?

### "Binary Tree", not "Binary Search Tree"

In a BST, `p.val` and `q.val` tell you which way to go: if both are smaller than the current
node, the answer is to the left; if they straddle, you are standing on it. That is `O(h)` with no
searching. Here the values carry zero structural information, so **you must find `p` and `q` by
searching**, and any solution that starts by comparing values is solving the wrong problem.

### "The lowest node that has both p and q as descendants"

Read it as a predicate over nodes: `good(v) = (p ∈ subtree(v)) and (q ∈ subtree(v))`, and we want
the deepest `v` with `good(v)`. That reading *is* the brute force, and it is worth writing down
because it is unarguably correct and gives you something to optimise.

### The set of "good" nodes is a path

If `good(v)` and `good(w)`, then `v` and `w` are both ancestors of `p`, so both lie on the
root-to-`p` path — meaning one is an ancestor of the other. So the good nodes form a chain from
the root down to the answer, and the answer is simply the last one on it. Nothing to compare or
tie-break: **there is exactly one deepest good node.**

### Exactly one node can see `p` on one side and `q` on the other

A node's left and right subtrees are disjoint. So "p is in my left subtree and q is in my right
subtree" can hold for at most one node in the entire tree — if it held for two, one would be an
ancestor of the other, and the ancestor would have both targets on the *same* side. This
uniqueness is what lets the optimal algorithm return the instant it sees both sides report
success: there is no second candidate to compare against.

### "A node can be a descendant of itself"

This clause converts the "p is above q" case from a special case into the same case: when we
reach `p` on the way down, `p` is already a valid answer for anything below it, so we can stop
descending that branch immediately. That early stop is not just an optimisation — it is what
makes example 2 come out as `5` instead of `2`.

### No parent pointers, but subtree information flows upward for free

We can only travel downward, yet the predicate we care about is about subtrees. **Post-order
DFS** is precisely the traversal in which both children have finished before the parent acts.
Whenever the fact you need about a node is a function of the facts about its children, post-order
is the shape of the answer.

---

# 5. Brute-Force Approach

## Intuition

Translate the definition literally. For each node, ask "does my subtree contain `p`?" and "does
my subtree contain `q`?" with a plain recursive search. Track the depth as you walk the tree and
remember the deepest node that answered yes to both.

Nothing here requires an insight — that is the point of a baseline. It is obviously correct
because it is a transcription of the definition.

## Algorithm

1. Write `subtree_contains(node, target)`: `False` for `None`; `True` if `node is target`;
   otherwise the OR of the two child calls.
2. Walk the whole tree with a second recursion `visit(node, depth)`.
3. At each node, if `depth` beats the best so far and both containment checks pass, record this
   node and its depth.
4. Return the recorded node.

## Python Code

```python
# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, x):
#         self.val = x
#         self.left = None
#         self.right = None


class Solution:
    def lowestCommonAncestor(self, root: "TreeNode", p: "TreeNode", q: "TreeNode") -> "TreeNode":
        def subtree_contains(node: "TreeNode", target: "TreeNode") -> bool:
            if node is None:
                return False
            if node is target:
                return True
            return subtree_contains(node.left, target) or subtree_contains(node.right, target)

        best = None
        best_depth = -1

        def visit(node: "TreeNode", depth: int) -> None:
            nonlocal best, best_depth
            if node is None:
                return
            if depth > best_depth and subtree_contains(node, p) and subtree_contains(node, q):
                best = node
                best_depth = depth
            visit(node.left, depth + 1)
            visit(node.right, depth + 1)

        visit(root, 0)
        return best
```

## Time Complexity

`visit` touches each of the `n` nodes once, and at each node it runs up to two containment
searches, each of which costs `O(|subtree(node)|)`.

So the total is `Θ(Σ_v |subtree(v)|)` — the constant 2 comes from searching for `p` and for `q`
separately, and the `and` short-circuit only helps when the first search fails. There is a neat
way to evaluate that sum: instead of counting
"for each node, how big is its subtree", count "for each node `u`, how many subtrees contain it"
— and `u` appears in the subtree of every one of its ancestors plus itself, which is
`depth(u) + 1`. Therefore

`Σ_v |subtree(v)| = Σ_u (depth(u) + 1)`.

- **Balanced tree:** average depth is `Θ(log n)`, so the total is `Θ(n log n)` — about
  1.7 × 10⁶ visits at `n = 10^5`. Survivable.
- **Chain (worst case):** depths are `0, 1, 2, …, n-1`, so the sum is `n(n+1)/2 = Θ(n²)` —
  about **5 × 10⁹ node visits** at `n = 10^5`. Hopeless in any language, let alone Python.

So: **`O(n·h)`, i.e. `Θ(n²)` worst case**.

## Space Complexity

**`O(h)`** for the recursion stack (`O(log n)` balanced, `O(n)` skewed) plus two scalars. No
auxiliary structure proportional to `n` is built.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is very specific and easy to name: **`subtree_contains(v, p)` is re-run from
scratch for every ancestor `v` of `p`, and each run rediscovers the same fact.** On the root-to-`p`
path, every single node runs a full search that ends at the same node `p`; the node just above
`p` learns "yes, `p` is below me" by scanning its whole subtree, and then its parent throws that
away and scans an even bigger subtree to learn the same thing.

A second, smaller waste: we run two independent searches per node (one for `p`, one for `q`)
over the same subtree, when a single traversal could look for both simultaneously.

And a third: we compute `good(v)` for *every* node, including the entire half of the tree that
contains neither target, when the answer is confined to a single root-to-`p` path.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Containment. `subtree_contains(v, p)` is called once per node `v`, and the answers of a node's
children are perfectly good ingredients for the node's own answer — `p` is below `v` if and only
if `v is p`, or `p` is below `v.left`, or `p` is below `v.right`. The brute force computes each of
those child answers and then computes the parent's answer *without using them*, from scratch.

Quantify it: the fact "`p` is somewhere below me" is recomputed `depth(p) + 1` times, each at a
cost that grows as you go up. That is the `Σ (depth(u) + 1)` sum from section 5, and it is the
entire gap between `Θ(n²)` and `Θ(n)`.

## What information do I wish I had?

> "When I am standing at a node, I wish I already knew — without searching — whether `p` is in my
> left subtree, my right subtree, or neither. Same for `q`."

If I had those four bits at every node, the answer would be immediate: the LCA is the unique node
where the two targets are on opposite sides, *or* a node that is itself one of the targets with
the other one below it.

## What data structure or technique provides that?

**Post-order DFS.** No extra data structure at all — just the order of operations. In a
post-order traversal, both recursive calls have already returned before the parent does anything,
so the children's answers are literally sitting in local variables when the parent needs them.
Each node is visited once, and its answer is `O(1)` work on top of its children's answers. The
repeated searching collapses into a single sweep.

That alone would already give `O(n)`: return a pair of booleans `(found_p, found_q)` from each
call, OR them together on the way up, and record the node where a pair first becomes `(True,
True)`. That solution is completely respectable and — importantly — it is the one to fall back on
if you cannot recall the trick below.

But there is a second compression available, and it is the reason this problem's canonical
solution is six lines:

> **Return a node instead of booleans.** Let the recursion return `None` for "neither target is
> in my subtree" and a *node* otherwise. Then the returned value carries two things at once: the
> fact that something was found, and the answer itself.

Under that encoding:

- Reaching `p` (or `q`) returns that node immediately — no need to look below it, because a node
  is its own descendant, so nothing deeper could be a better answer *on this branch*.
- A node whose **both** children returned non-`None` has the targets on opposite sides, so it is
  the split point: it returns **itself**.
- A node with exactly one non-`None` child result just forwards it upward — "the interesting
  thing on my side is over there".

The two channels (membership flag and answer) are merged into one return value. That is only
legitimate because of the guarantee that both `p` and `q` are present: with a boolean pair you
could tell "found only `p`" apart from "found both", but a single node cannot — and the guarantee
makes that distinction unnecessary. Say this out loud in the interview; it is the difference
between reciting the solution and understanding it.

## What complexity does that remove?

- **Time: `O(n·h)` → `O(n)`.** The `h` factor was the cost of re-answering containment at every
  level; post-order answers it once per node. At `n = 10^5` on a chain that is 5 × 10⁹ → 10^5,
  a factor of ~50,000.
- **Traversals: two per node → one for the whole tree.** Both targets are searched for
  simultaneously, and the early return at `p`/`q` means whole subtrees below the targets are
  never entered at all.
- **Space: unchanged at `O(h)`**, and this is worth being honest about — the recursion stack is
  the same size as before. The saving is entirely in time.
- **Code: two nested recursions plus `nonlocal` bookkeeping → one function with three
  branches.** Which matters, because the shorter version is far easier to get right under
  pressure once you can justify it.

---

# 7. Optimal Approach

## Core Idea

One post-order DFS. Each call answers a single question about its own subtree, encoded as a node:

- `None` — "neither target is down here";
- a node — "here is the best answer available from my subtree".

At a node: if it is `None` or is one of the targets, return it immediately. Otherwise recurse on
both children. If both came back non-`None`, the targets split here, so return this node. If
exactly one came back non-`None`, forward it up unchanged.

## Why This Works

Two facts do all the work.

First, the **split node is the LCA**: if `p` is in the left subtree of `v` and `q` is in the
right subtree of `v`, then `v` is a common ancestor, and nothing below `v` can be one, because
everything below `v` lives entirely inside one of the two subtrees and therefore misses one of
the targets. Section 12 makes this precise.

Second, once the LCA has been identified, **every ancestor of it forwards it unchanged**: an
ancestor `a` of the LCA has both targets inside one of its subtrees (the one containing the
LCA), so its other child returns `None`, so `a` takes the "exactly one non-`None`" branch and
passes the LCA up. The answer therefore travels intact from the split node to the root.

## Invariant

State it as a single sentence, because the three "cases" are really one formula. Write
`S(v) = subtree(v) ∩ {p, q}` for the set of targets inside `v`'s subtree.

> **`lowestCommonAncestor(v, p, q)` returns `LCA(S(v))`** — the lowest common ancestor of the
> targets that are actually inside `v`'s subtree — with the conventions `LCA(∅) = None` and
> `LCA({x}) = x` (a node is its own ancestor).

Unfolded into the three cases the code visibly produces:

1. **`S(v) = ∅`** (neither `p` nor `q` is anywhere in `v`'s subtree) → the call returns
   **`None`**. This includes every `v = None`.
2. **`S(v) = {x}`** for exactly one target `x` → the call returns **`x` itself**, not some
   ancestor of `x` and not `v`. The recursion finds `x`, returns it, and every node between `x`
   and `v` sees exactly one non-`None` child and forwards it untouched.
3. **`S(v) = {p, q}`** (both targets are inside `v`'s subtree) → the call returns **the true
   LCA of `p` and `q`**, which is guaranteed to lie inside `v`'s subtree. Note this case
   silently absorbs the "one target is an ancestor of the other" configuration: if `p` is an
   ancestor of `q` and both are under `v`, the recursion meets `p` first and returns `p`, which
   *is* `LCA(p, q)`.

Two consequences worth having ready:

- The top-level call is case 3 by the problem's guarantee, so the root call returns the answer.
- Cases 2 and 3 both return a node, and the code cannot tell them apart — which is exactly why
  the "both nodes are guaranteed present" clause is load-bearing rather than decorative.

---

# 8. Step-by-Step Optimal Algorithm

1. If the current node is `None`, return `None` — there is nothing here to report.
2. If the current node **is** `p` or **is** `q` (identity, not value), return the current node
   immediately, without recursing. It is the highest possible answer on this branch, because a
   node is its own descendant.
3. Otherwise recurse into the **left** child and store the result.
4. Recurse into the **right** child and store the result. Do this unconditionally — do not skip
   it because the left call found something.
5. If **both** results are non-`None`, the two targets were found on opposite sides. Return the
   current node.
6. Otherwise return whichever result is non-`None` (or `None` if neither is). One line:
   `return left if left is not None else right`.
7. The value returned by the top-level call on `root` is the LCA.

The single most important ordering detail is step 4: both recursive calls must complete before
any decision is made. That is what "post-order" means here, and skipping the right call when the
left one succeeded is the bug that breaks the split case.

---

# 9. Optimal Python Solution

```python
# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, x):
#         self.val = x
#         self.left = None
#         self.right = None


class Solution:
    def lowestCommonAncestor(self, root: "TreeNode", p: "TreeNode", q: "TreeNode") -> "TreeNode":
        if root is None or root is p or root is q:
            # Nothing here, or this node is itself a target - and a target is
            # the highest possible answer anywhere below it.
            return root

        left = self.lowestCommonAncestor(root.left, p, q)
        right = self.lowestCommonAncestor(root.right, p, q)

        if left is not None and right is not None:
            # The two targets were found on opposite sides, so they split here.
            return root

        # At most one side found anything; hand that result straight up.
        return left if left is not None else right
```

---

# 10. Optimal Complexity

## Time Complexity

**`O(n)`**, and tighter than that in practice.

Every node is the argument of at most one call: the root is called once, and each other node is
called exactly once, by its parent, before the parent does anything else. Inside a call, the work
excluding the recursive calls is two identity comparisons, two `is not None` tests and a return —
all `O(1)`. So the total is `O(n)` calls × `O(1)` = **`O(n)`**.

The early return at step 2 means we never enter the subtree *below* a target. So the nodes
actually visited are those not strictly below `p` or `q`, which can be far fewer than `n` — in
the 3000-node chain I tested, targets near the root cost about a dozen frames while targets at
the bottom cost 3000. The worst case is still `Θ(n)` (both targets in the last leaves visited),
so `O(n)` is the number to quote.

## Space Complexity

**`O(h)`** where `h` is the height of the tree: the recursion stack holds one frame per level of
the current root-to-node path, and each frame stores only `left`, `right` and the three
parameters. There is no auxiliary structure — no visited set, no map, no output list.

- Balanced tree: `h = Θ(log n)` ≈ 17 frames at `n = 10^5`.
- Skewed tree: `h = n`, so `Θ(n)` frames.

**This is a real, practical hazard in Python, not a theoretical footnote.** The default recursion
limit is 1000 frames. I measured it: a left chain of 3000 nodes with both targets near the bottom
raises `RecursionError` with the defaults, and it succeeds with `sys.setrecursionlimit(300000)`
and a 256 MB thread stack. On LeetCode this problem's Python submissions usually pass because the
generated test trees are not maximally skewed, but if depth is a stated concern the honest
answers are: raise the limit, or use the iterative parent-map version in section 21, which uses
`O(n)` heap memory and no call stack at all.

---

# 11. Why Is This Optimal?

For a **single query**, yes, up to constant factors.

The lower bound argument: we are given `p` and `q` as bare references, with no parent pointers
and no index from values to nodes. The only way to learn anything about where they sit is to walk
edges from the root. Suppose an algorithm answers after visiting a strict subset of the nodes,
having never visited some node `u`. An adversary can then build two trees, identical on
everything the algorithm looked at, that differ in whether `q` hangs below `u` or somewhere else
— and those two trees have different answers. So in the worst case every node must be visited,
giving **`Ω(n)`**, and this algorithm is `O(n)`.

Space `O(h)` is the natural floor for a DFS of a tree with no parent pointers: you must remember
how to get back up, and the path back up is `h` long. An explicit stack has the same bound.
(Morris-style `O(1)`-space traversal exists for trees, but it mutates the tree during traversal
and is not something to propose here.)

The honest qualification: **`O(n)` per query is not optimal if there are many queries.** With
`Q` queries on the same tree, `O(nQ)` is beaten by preprocessing — binary lifting gives `O(n log
n)` setup and `O(log n)` per query, and an Euler tour plus a sparse table gives `O(n log n)`
setup and `O(1)` per query. That is why "Binary Lifting" appears in this problem's topic list
even though the intended single-query answer does not use it. If the interviewer says "now
answer a million queries", the `O(n)` scan is the wrong answer.

---

# 12. Correctness Reasoning

We prove the invariant of section 7, then read the theorem off it.

**Setup.** Fix `p` and `q`, distinct nodes both present in the tree. For a node `v`, let
`S(v) = subtree(v) ∩ {p, q}`, where `subtree(v)` includes `v` itself. Define `LCA(∅) = None` and
`LCA({x}) = x`. Let `f(v)` be the value returned by `lowestCommonAncestor(v, p, q)`.

**Claim: `f(v) = LCA(S(v))` for every `v`.** Induction on the height of `v`'s subtree.

*Base case, `v = None`.* `S(v) = ∅` and the code returns `None = LCA(∅)`. ✓

*Case A: `v is p` (symmetrically `v is q`).* The code returns `v` without recursing.
 - If `S(v) = {p}`, then `LCA({p}) = p = v`. ✓
 - If `S(v) = {p, q}`, then `q ∈ subtree(p)`, i.e. `q` is a descendant of `p`. Then `p` is a
   common ancestor of both (using "a node is a descendant of itself" for `p`), and no descendant
   of `p` can be an ancestor of `p`, so `p` is the lowest. `LCA(p, q) = p = v`. ✓

 Note this case is why *not* recursing is correct: anything found deeper would be a worse (higher
 in value, lower in the tree, but not an ancestor of `p`) candidate.

*Case B: `v` is neither `p` nor `q`.* Then `subtree(v) = {v} ⊎ subtree(v.left) ⊎ subtree(v.right)`,
and since `v ∉ {p, q}`, we get the **disjoint** decomposition
`S(v) = S(v.left) ⊎ S(v.right)`. By the induction hypothesis, `left = LCA(S(v.left))` and
`right = LCA(S(v.right))`, and by the conventions, `left is None` exactly when `S(v.left) = ∅`
(likewise on the right).

- **B1 — both children returned non-`None`.** Then `S(v.left) ≠ ∅ ≠ S(v.right)`, and since the
  two sets are disjoint subsets of the two-element set `{p, q}`, each must be a singleton:
  without loss of generality `S(v.left) = {p}` and `S(v.right) = {q}`. So `S(v) = {p, q}` and the
  code returns `v`. We must show `v = LCA(p, q)`:
  1. *`v` is a common ancestor.* `p ∈ subtree(v.left) ⊆ subtree(v)` and likewise `q`. ✓
  2. *No strictly lower node is a common ancestor.* Let `w` be any common ancestor of `p` and
     `q` other than `v` that is a descendant of `v`. Every such `w` lies inside `subtree(v.left)`
     or inside `subtree(v.right)` — those are the only places to be, below `v`. Say
     `w ∈ subtree(v.left)`. Then `subtree(w) ⊆ subtree(v.left)`, which contains `p` but **not**
     `q` (the two subtrees are disjoint and `q` is on the right). So `q ∉ subtree(w)` and `w` is
     not a common ancestor after all — contradiction. The mirror argument handles the right side.
  3. Therefore `v` is a common ancestor and no descendant of `v` is, so `v` is the **lowest**
     common ancestor. `f(v) = v = LCA(S(v))`. ✓

  **This is the "first node that sees both sides non-null" claim, proved.** The essential
  ingredient is *disjointness of sibling subtrees*: it is what forbids any deeper node from
  seeing both targets.

- **B2 — exactly one child returned non-`None`,** say the left. Then `S(v.right) = ∅`, so
  `S(v) = S(v.left)`, and the code returns `left = LCA(S(v.left)) = LCA(S(v))`. ✓
  (Concretely: if `S(v.left)` is a singleton `{x}`, `v` forwards `x` up; if it is `{p, q}`, `v`
  forwards the already-found LCA up. The code does not know or care which.)

- **B3 — both children returned `None`.** Then `S(v) = ∅` and the code returns `None`. ✓

This exhausts the cases, so the claim holds for all `v`. ∎

**The theorem.** At the root, `S(root) = {p, q}` because both targets are guaranteed present.
By the claim, `f(root) = LCA({p, q})` — the answer. ∎

**Uniqueness of the split node** (a corollary worth stating, since it explains why no comparison
or tie-breaking is ever needed): case B1 can fire at only one node in the whole tree. If it fired
at two nodes `v` and `v'`, both would be common ancestors of `p` and `q`, hence both on the
root-to-`p` path, so one would be an ancestor of the other — but then the ancestor would have
both targets inside a *single* child subtree, which is case B2, not B1. Contradiction.

**Where the guarantee is load-bearing.** Cases 2 and 3 of the invariant both return a node, and
the return value alone cannot distinguish them. If `q` were absent from the tree, `f(root)` would
be `LCA({p}) = p` — a confident, wrong-looking answer with no error. The function is correct
*relative to* the promise that both targets exist. If the interviewer removes that promise, the
fix is to return a `(node, found_count)` pair, or to run one containment check on the result, or
to count matches during the traversal and return `None` unless the count reached 2.

**Termination.** Each call recurses only on strictly smaller subtrees (children), and the tree is
finite and acyclic, so the recursion depth is bounded by the height and the process terminates.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| One target is an ancestor of the other | `root = [3,5,1,6,2,0,8,null,null,7,4]`, `p = 5`, `q = 4` → **5** | Returning the deepest node with two non-null children (gives 2), or requiring a *strict* ancestor | The `root is p or root is q` early return fires at 5 and stops descending, so 5 is reported |
| The root is the answer | same tree, `p = 5`, `q = 1` → **3** | An implementation that stops as soon as the left call succeeds and never inspects the right subtree | Both recursive calls always run; at 3 both are non-`None`, so 3 is returned |
| Targets are siblings | same tree, `p = 7`, `q = 4` → **2** | Off-by-one "return the parent of the split" logic | The split is detected at 2 itself, which is returned directly |
| Minimum tree (n = 2) | `root = [1,2]`, `p = 1`, `q = 2` → **1** | Assuming the LCA has two children, or that the root cannot be a target | The root matches `root is p` and returns immediately |
| Degenerate chain, targets at the bottom | left chain of 10^5 nodes, `p` and `q` the last two | `RecursionError` — the default limit is 1000 frames; measured to blow up at depth 3000 | Algorithmically fine (`O(h)` stack); needs `sys.setrecursionlimit` or the iterative version in section 21 |
| Duplicate values (outside this problem's contract, common as a follow-up) | two different nodes both valued `2` | Comparing `root.val == p.val` matches the wrong node and returns a bogus ancestor | Comparing with `is` matches the exact node object, so duplicates are irrelevant |
| A target is absent (outside the contract) | `q` not in the tree | Believing the function detects it — it returns `p` with no error | It does not detect it, by design; state the assumption, and if the guarantee is dropped, count matches during the traversal |
| Large / negative values | values `-10^9` and `10^9` | Value-based shortcuts, or BST-style comparisons | The algorithm never reads `.val` at all |

---

# 14. Dry Run the Optimal Solution

Tree (LeetCode example): `root = [3,5,1,6,2,0,8,null,null,7,4]`

```
          3
        /   \
       5     1
      / \   / \
     6   2 0   8
        / \
       7   4
```

Trace with `p = 6`, `q = 4` (expected answer: **5**). Rows are in the order events actually
happen — a call going down, or a call returning.

| # | at node | left result | right result | what happens | returns |
| - | ------- | ----------- | ------------ | ------------ | ------- |
| 1 | 3 | — | — | not a target → recurse left | (pending) |
| 2 | 5 | — | — | not a target → recurse left | (pending) |
| 3 | 6 | — | — | **`root is p`** → stop immediately | **6** |
| 4 | 5 | 6 | — | left found something → recurse right | (pending) |
| 5 | 2 | — | — | not a target → recurse left | (pending) |
| 6 | 7 | `None` | `None` | leaf, not a target | `None` |
| 7 | 2 | `None` | — | left empty → recurse right | (pending) |
| 8 | 4 | — | — | **`root is q`** → stop immediately | **4** |
| 9 | 2 | `None` | 4 | exactly one side non-`None` → forward it | **4** |
| 10 | 5 | 6 | 4 | **both sides non-`None` → this is the split** | **5** |
| 11 | 3 | 5 | — | left non-`None` → still must recurse right | (pending) |
| 12 | 1 | `None` | `None` | visits 0 and 8, neither is a target | `None` |
| 13 | 3 | 5 | `None` | exactly one side non-`None` → forward unchanged | **5** |

Three things to read off this trace:

- Row 3 and row 8 show case 2 of the invariant (`S = {x}` → return `x` itself).
- Row 10 is the only row in the entire run where both sides are non-`None` — the uniqueness
  proved in section 12.
- Rows 11–13 show the answer being carried up untouched. Note row 11: even though the left call
  already produced a node, the right call still runs. Skipping it is the classic bug, and on
  `p = 5, q = 1` it would return 5 instead of 3.

---

# 15. How I Would Explain This While Coding

> "The definition says the deepest node with both `p` and `q` in its subtree, so the honest
> baseline is: for every node, search its subtree twice and keep the deepest that contains both.
> That's `O(n·h)` — quadratic on a chain — and the waste is obvious: every ancestor of `p`
> rediscovers 'p is below me' by re-scanning.
>
> So I want each node to learn that from its children instead of from a search, which means
> post-order. And rather than passing booleans up, I'll pass a node: `None` means 'neither target
> is down here', and anything else means 'here's the best answer from my side'.
>
> Three branches. If the node is null or is one of the targets, return it — a node counts as its
> own descendant, so if I've landed on `p`, nothing below it can be a better answer on this
> branch. Otherwise recurse both sides. If both come back non-null, then `p` and `q` are on
> opposite sides of me, so I'm the split point — return myself. Otherwise pass up whichever side
> found something.
>
> The reason the split node is the answer is that sibling subtrees are disjoint: anything below
> me lives entirely on one side, so it can only see one of the two targets. And after that node
> returns itself, every ancestor sees exactly one non-null child, so the answer rides up to the
> root unchanged.
>
> One pass, `O(n)` time, `O(h)` stack. And it leans on both targets actually being in the tree —
> if one were missing I'd return the other one and never notice."

---

# 16. How I Should Code It in an Interview

1. Write the base case first, and write it as one line: `if root is None or root is p or root is
   q: return root`. Say why the three conditions are fused: all three mean "return whatever I am
   standing on".
2. Two recursive calls, into named variables `left` and `right`, on separate lines. Resist the
   urge to inline them into the `if`.
3. `if left is not None and right is not None: return root`.
4. `return left if left is not None else right`.

Order-of-operations traps that actually bite here:

> **Both recursive calls must run before any decision.** The tempting "optimisation"
> `left = f(root.left); if left is not None: return left` is wrong: at the split node it returns
> `p` instead of the split node. On the example tree with `p = 5, q = 1` it returns 5 instead
> of 3. Post-order means *after both children*, and that is not negotiable.

> **Check `root is p or root is q` BEFORE recursing, not after.** If you recurse first and only
> then test whether you are a target, you will descend below `p`, and when `q` is under `p` you
> will return `q`'s position rather than `p`. The early test is what implements "a node is a
> descendant of itself".

> **Compare with `is`, not `==` on `.val`.** They agree here because values are unique, but `is`
> is what the API actually offers, and it is the version that survives the "what if values
> repeat?" follow-up. Saying this while you type it is a cheap, genuine point.

> **Return the node, not `node.val`.** The signature returns `TreeNode`. LeetCode prints the
> value, which makes it easy to convince yourself either is fine — it is not.

> **`if left and right` versus `if left is not None and right is not None`.** They behave
> identically for LeetCode's `TreeNode` (it defines no `__bool__` or `__len__`, so every node is
> truthy), but the explicit form is unambiguous and costs nothing. Mention that a node whose
> class defined `__len__` could be falsy — this is the kind of detail that reads as care rather
> than pedantry.

Finally, if the interviewer raises tree depth: say `sys.setrecursionlimit(10 ** 6)` at module
level, or offer the iterative version. Do not pretend the recursion is depth-safe at `n = 10^5`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
root = [3,5,1,6,2,0,8,null,null,7,4], p = 5, q = 1
Expected: 3
The split-at-the-root case. Catches any version that returns as soon as the left call succeeds
(it would return 5) and confirms both recursive calls always run.
```

```text
root = [3,5,1,6,2,0,8,null,null,7,4], p = 5, q = 4
Expected: 5
The self-ancestor case. Catches a solution that only reports strict ancestors (returns 2) and
confirms the `root is p` early return happens BEFORE recursing.
```

```text
root = [3,5,1,6,2,0,8,null,null,7,4], p = 7, q = 4
Expected: 2
Both targets are leaves under one parent, deep in the tree. Catches off-by-one "return the
parent of the split" logic and confirms the result propagates untouched through 5 and 3.
```

```text
root = [1,2], p = 1, q = 2
Expected: 1
Minimum-size tree, root is one of the targets, one child is null. Catches any assumption that
the LCA has two children, and catches null-dereferences on the missing right child.
```

```text
left chain of 100000 nodes, p = node at depth 99998, q = node at depth 99999
Expected: the node at depth 99998
The recursion-depth case. With Python's default limit this raises RecursionError; it is the test
that tells you whether to raise the limit or switch to the iterative version.
```

```text
root where two different nodes both hold the value 2, p = a leaf under the left 2, q = the right 2
Expected: the root
Out of contract for this problem, but it is the standard follow-up. Catches `root.val == p.val`
comparisons, which match the wrong node and return a wrong ancestor.
```

---

# 18. Common Interview Mistakes

- **Short-circuiting after the left recursion.** `if left: return left` before computing `right`
  turns the algorithm into "find `p` or `q`, whichever comes first", which returns a target
  instead of the split node whenever the targets straddle a subtree.
- **Testing "am I a target?" after recursing** instead of before, which breaks the case where one
  target is an ancestor of the other — the very case example 2 exists to catch.
- **Trying to use BST logic.** Comparing `p.val` and `q.val` to `root.val` and picking a
  direction is correct for LeetCode 235 and silently wrong here; the values carry no structural
  meaning in a general binary tree.
- **Returning `root.val`** instead of `root`, or building a value-keyed map and returning a
  reconstructed node.
- **Believing the function detects a missing target.** It returns the other target, cheerfully.
  If the guarantee is dropped you must count matches, and candidates routinely miss this when
  the interviewer changes the constraint mid-question.
- **Assuming the LCA has two non-null children.** It does when the targets split, but not when
  one target *is* the answer — and that case has whatever children it happens to have.
- **Ignoring recursion depth at `n = 10^5`.** A chain-shaped tree is a legal input and 10^5
  frames is 100× Python's default limit. Even if the judge's data happens not to include one,
  saying "this recurses to the height of the tree, which can be `n`, so in Python I'd raise the
  limit or go iterative" is a genuine engineering observation.
- **Over-engineering with a parent map when a single recursion suffices** — the parent-map
  version is a fine alternative (section 21) but it uses `O(n)` extra memory to solve a problem
  the recursion solves with `O(h)`; reaching for it first suggests you did not see the post-order
  structure.
- **Skipping the brute force.** "Deepest node whose subtree contains both, `O(n·h)`, quadratic on
  a chain" takes twenty seconds to say and establishes that the six-line solution is a derivation
  rather than a memory.

---

# 19. Pattern Recognition

## Main Pattern

**Post-order (bottom-up) DFS on a tree, where each call returns a compact summary of its subtree
and the parent combines the children's summaries in `O(1)`.** The specific twist here is that the
summary is a *witness node* rather than a boolean or a number, so one return value carries both
"did I find anything" and "what is the answer".

## What clues should make me think of it?

- **The quantity you need at a node is defined over its subtree** — "does my subtree contain X",
  "how deep is my subtree", "what is the max path sum through me". Subtree facts compose from
  children, and post-order is the traversal that has the children's answers in hand.
- **The brute force is "for every node, scan its subtree"**, giving `Σ (depth(u) + 1)` work. That
  exact sum is the fingerprint of a problem that collapses to one pass.
- **The answer is a single node or value determined by where two things meet.** Meeting points
  are found by combining information arriving from different branches.
- **There are no parent pointers**, so upward information must be manufactured by the return
  values of a downward traversal.

## When should I NOT use this pattern?

- **When it is a BST.** Then LeetCode 235's `O(h)` descent — go left if both values are smaller,
  right if both are larger, else you are standing on the LCA — is strictly better and uses `O(1)`
  space iteratively.
- **When there will be many LCA queries on a fixed tree.** One `O(n)` pass per query loses to
  `O(n log n)` preprocessing with binary lifting (`O(log n)` per query) or Euler tour + sparse
  table (`O(1)` per query).
- **When parent pointers exist.** Then walk up from both nodes and intersect the chains — `O(h)`
  time, `O(1)` space with the two-pointer length-equalising trick.
- **When the tree is deep and the language's stack is shallow.** Post-order is still the right
  idea, but you may have to write it with an explicit stack.

## Related pattern

Structurally this is the same shape as `Diameter of a Binary Tree`, `Maximum Path Sum` and
`Balanced Binary Tree`: each returns "the best value contained entirely in my subtree" while also
combining left and right results at the current node. It is also the tree version of the merge
step in divide and conquer — solve both halves, then do `O(1)` work to combine, which is why the
total is one linear pass. Within this problem list, the closest relatives are the DFS-on-grid
problems (`Number of Islands`, problem 20) in that both replace a repeated search with a single
traversal that remembers what it has learned.

---

# 20. Interview Follow-Ups

**"What if it were a binary search tree?"**
Walk down from the root: if both values are less than the current node's, go left; if both are
greater, go right; otherwise the current node is the LCA (the targets straddle it, or one of them
*is* it). `O(h)` time, `O(1)` space iteratively, and no search at all — the ordering does the
work that the post-order pass does here. That is LeetCode 235.

**"What if the nodes have parent pointers?"**
Then it is exactly "intersection of two linked lists": walk from `p` to the root and from `q` to
the root and find the first shared node. Either store `p`'s ancestors in a set (`O(h)` memory),
or compute both depths, advance the deeper pointer by the difference, then step both up in
lockstep — `O(h)` time, `O(1)` space.

**"Now answer 10^6 LCA queries on the same tree."**
Preprocess. Binary lifting: store `up[k][v]` = the `2^k`-th ancestor of `v`, built in
`O(n log n)`; per query, lift the deeper node to the shallower one's depth, then lift both
together from the largest jump down — `O(log n)` per query. Or Euler tour + sparse-table RMQ:
`O(n log n)` build, `O(1)` per query. Mention that this is why the topic list includes binary
lifting even though the intended answer does not.

**"What if `p` or `q` might not be in the tree?"**
The current function cannot tell you — it returns the one it found. Two clean fixes: (a) run the
recursion, then verify the result's subtree actually contains both (one extra `O(n)` pass); or
(b) carry a counter — during the post-order pass, increment a `nonlocal` counter each time you
identify a target, and return the recorded answer only if the counter reached 2. Option (b) keeps
it to a single pass.

**"Find the LCA of `k` nodes, not two."**
Same post-order recursion with a count instead of a witness: each call returns how many of the
`k` targets are in its subtree, and you record the deepest node whose count reaches `k`. Still one
pass, `O(n + k)`. Equivalently, fold pairwise: `LCA(a, b, c) = LCA(LCA(a, b), c)`, which is
correct because LCA is associative on trees — but that costs one pass per fold.

**"Write it iteratively."**
Section 21's parent map is the simplest honest answer. A direct iterative post-order with an
explicit stack also works and keeps `O(h)` memory, but it needs a "have I already processed my
children?" marker per frame and is much easier to get wrong on a whiteboard.

**"What if it is a DAG rather than a tree?"**
The notion breaks down: a node can have several parents, so there can be several lowest common
ancestors and "deepest" is no longer well defined by a single path. You would define it as the
common ancestors with no common-ancestor descendants, and compute reachability sets — a genuinely
different, much harder problem.

---

# 21. Alternative Optimal Approach

**Iterative: build a parent map, then intersect the two ancestor chains.**

```python
# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, x):
#         self.val = x
#         self.left = None
#         self.right = None


class Solution:
    def lowestCommonAncestor(self, root: "TreeNode", p: "TreeNode", q: "TreeNode") -> "TreeNode":
        parent = {root: None}
        stack = [root]

        # Walk the tree until both targets have a recorded parent.
        while p not in parent or q not in parent:
            node = stack.pop()
            for child in (node.left, node.right):
                if child is not None:
                    parent[child] = node
                    stack.append(child)

        ancestors = set()
        node = p
        while node is not None:
            ancestors.add(node)
            node = parent[node]

        node = q
        while node not in ancestors:
            node = parent[node]
        return node
```

This manufactures the parent pointers the tree does not have, then solves the easy version of the
problem. Complexity: `O(n)` time (the traversal stops early once both targets are seen, and each
chain walk is `O(h)`), `O(n)` space for the map and the stack.

When to prefer it: **when recursion depth is a real risk** — it uses no call stack, so a 10^5-node
chain is fine with Python's default settings, which I verified. Also when you will answer several
queries on the same tree, since the parent map can be built once and reused.

When not to: it costs `O(n)` heap memory against the recursion's `O(h)`, it is three loops instead
of three branches, and the `while p not in parent or q not in parent` header quietly assumes both
targets exist (if one does not, `stack.pop()` eventually raises `IndexError` on an empty list —
arguably better than the recursion's silent wrong answer, but still not a graceful failure).

A third variant worth knowing but not writing first: **collect the root-to-`p` and root-to-`q`
paths** as lists, then walk them in parallel and return the last node they agree on. It is the
most obviously-correct formulation and the easiest to explain, at `O(n)` time and `O(h)` space
for the two paths — a good fallback if you blank on the post-order return-value trick, and it
also makes the "are both nodes actually present?" check trivial, since a missing node yields an
empty path.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Post-order DFS returning a witness node; combine children in `O(1)` at each parent
**Brute Force:** For every node, search its subtree for `p` and for `q`; keep the deepest node
where both are found
**Brute Time:** `O(n·h)` = `Σ(depth(u)+1)` → `Θ(n²)` on a chain, ~5×10⁹ visits at `n = 10^5`
**Bottleneck:** "Is `p` below me?" is recomputed from scratch by every ancestor of `p`
**Key Insight:** Return a *node* instead of a boolean — `None` = nothing here, a node = the best
answer from my side; the one node whose two sides both report non-`None` is the LCA, because
sibling subtrees are disjoint so nothing deeper can see both targets
**Optimal Algorithm:** `if root is None/p/q: return root`; recurse both sides; both non-`None` →
return `root`; else forward the non-`None` one
**Optimal Time:** `O(n)` — each node is the argument of at most one call, `O(1)` work per call
**Optimal Space:** `O(h)` recursion stack — `O(log n)` balanced, `O(n)` skewed
**Invariant:** A call on `v` returns `LCA(subtree(v) ∩ {p, q})`, with `LCA(∅) = None` and
`LCA({x}) = x` — i.e. `None` / the single target itself / the true LCA
**Main Edge Case:** `p` is an ancestor of `q` → answer is `p`, handled by testing
`root is p or root is q` **before** recursing (plus: a 10^5-deep chain blows Python's stack)
**Main Coding Trap:** Never return after the left call — both recursive calls must complete
before deciding

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. I checked by title ("Lowest Common Ancestor of a Binary Tree"), by LeetCode slug
(`lowest-common-ancestor-of-a-binary-tree`), by normalised filename (`lowest_common_ancestor*`,
`048_*`) and by the shorthand `lca`; nothing matched.

If an implementation turns up later, four checks decide whether it is the version worth keeping:
(a) does it recurse into **both** children before deciding, or does it return early on a
successful left call — test `p = 5, q = 1` on the example tree; (b) does it test
`root is p or root is q` **before** recursing, which is what makes the ancestor-of case return
`p` — test `p = 5, q = 4`; (c) does it compare node identity rather than `.val`, which is what
survives duplicate values; and (d) does it return a `TreeNode` rather than an `int`.
