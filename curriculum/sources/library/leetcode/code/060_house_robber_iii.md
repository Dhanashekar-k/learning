# House Robber III

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/house-robber-iii
**Topics:** Dynamic Programming, Tree, Depth-First Search, Binary Tree
**Main Pattern:** Tree DP — post-order DFS returning a two-state `(take, skip)` pair
**CSV Position:** 60
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

The houses form a **binary tree**. Each node holds an amount of money. We must choose a set of
houses to rob so that the total is as large as possible, subject to one rule: **we may never rob
two houses joined by an edge** — that is, never a node and its own parent. Return the maximum
total.

Stripped of the story, this is: *find a maximum-weight independent set in a binary tree.*

The details that actually change the code:

- The forbidden pairs are **only parent-child**. Two siblings are fine. A node and its
  **grandchild** are fine. That second one is the whole point of the problem: the answer is
  frequently "root plus all four grandchildren", which is illegal in the intuitive reading where
  you imagine alternating whole levels and is perfectly legal here.
- Node values are in `[0, 10^4]`, so **non-negative**. There is never a reason to skip a house
  because it is worthless; the only reason to skip is the adjacency rule.
- The tree has between 1 and `10^4` nodes. Nothing says it is balanced. A legal input is a
  10,000-node path, which matters enormously in Python.
- We return a single integer — the total — not the set of houses.
- Maximum possible answer is `10^4 · 10^4 = 10^8`, which fits in a 32-bit int with room to
  spare, so overflow is a non-issue even in Java or C++.

What makes it hard is not the recursion; it is that **"the best you can get from this subtree"
is not enough information for the parent to use.** The parent needs to know something more
specific: "the best you can get from this subtree *given that you didn't take the child
itself*". Recognising that a single number is a lossy summary — and fixing it — is the entire
problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as maximum-weight independent set on a tree, and immediately pin down what
   "adjacent" means: parent-child only.
2. Say out loud that grandchildren are allowed, and give the tiny example that proves the answer
   is not "pick the better of the even levels and the odd levels".
3. Note that a tree has no cycles, which is why this is tractable at all — the same problem on a
   general graph is NP-hard.
4. Name the brute force: at each node, either take it and jump to the four grandchildren, or
   skip it and recurse on the two children.
5. Then measure the brute force and find the repeated work.

Something you could actually say:

> "So each node is a house, and the only rule is I can't take a node and its parent together.
> Siblings are fine, and — importantly — a node and its grandchild are fine, so this isn't just
> 'take every other level'. Let me check that with a quick example: root 1, left child 2, right
> child 3, and the right child has a child worth 4. Levels are 1, then 5, then 4, so the best
> whole-level answer is 5. But I can take the left child 2 and the grandchild 4 for 6. So the
> optimum genuinely mixes levels.
>
> The natural recursion is: at each node I either rob it — which forbids both children but
> leaves all four grandchildren available — or I skip it and let each child decide for itself.
> That's correct but it recomputes subtrees, so I want to measure how badly before I fix it."

---

# 3. Clarifying Questions

- **Can the tree be a long chain, or is some balance guaranteed?** This is the one that changes
  the *implementation* rather than the algorithm: at `10^4` nodes a path is 10,000 frames deep,
  which blows Python's default recursion limit of 1000.
- Are node values guaranteed non-negative? (The statement says `0 <= Node.val <= 10^4`. Knowing
  this lets me skip reasoning about whether skipping a node could ever be forced.)
- Do you want the total, or the actual set of houses robbed?
- Is `root` guaranteed non-null? (Constraints say at least one node, but a `None` guard costs
  nothing and makes the recursion total.)
- Is the tree strictly binary, or should I write it so it generalises to n-ary children?
- Can I mutate the nodes — e.g. cache results on the node objects themselves — or must the tree
  be left untouched?

**Which constraints actually decide the algorithm.** `n <= 10^4` rules out anything exponential,
so a plain recursion that revisits subtrees is not acceptable; we need each node to be settled
once, i.e. `O(n)`. The absence of any balance guarantee means the height can be `Θ(n)`, so the
`O(h)` recursion stack is `O(n)` in the worst case and Python's frame limit becomes a genuine
engineering concern rather than a footnote. Values bounded by `10^4` and non-negative make the
arithmetic trivial and confirm that no pruning-by-sign reasoning is needed.

---

# 4. What Should I Notice?

### "Two directly-linked houses" is an edge constraint, and edges here form a tree

The forbidden relation is exactly "shares an edge". A set with no two adjacent members is an
**independent set**. Maximum-weight independent set is NP-hard on general graphs — but on a
tree it is linear time, and the reason is structural: a tree has no cycles, so deleting a node
splits the remaining graph into components (its subtrees) that share neither vertices nor edges.
Disjoint, non-interacting subproblems is exactly the precondition for divide-and-conquer DP.
Noticing "tree ⇒ subproblems are independent" is what licenses everything that follows.

### The constraint reaches exactly one level up, and no further

Whether I may take node `v` depends on one bit of the outside world: was `v`'s parent taken?
Nothing about `v`'s grandparent, siblings, or the rest of the tree matters. A constraint whose
reach is exactly one edge means the DP state is `(node, was_parent_taken)` — two states per
node, `2n` states total. When you can count the states like that and the count is linear, an
`O(n)` algorithm exists.

### "Best from this subtree" is a lossy summary — this is the crux

Suppose I define `best(v)` = the maximum obtainable from `v`'s subtree with no external
constraint. Can the parent `p` use it? Only in the branch where `p` is skipped. In the branch
where `p` is taken, `p` needs "best from `v`'s subtree **given `v` itself is not taken**", and
`best(v)` does not answer that — it may well have achieved its maximum by taking `v`.

There are only two ways out. Either reach *past* the children to the grandchildren (which is the
brute force, and it duplicates work), or **make the child report both numbers**. That second
option is the whole solution, and it is worth saying explicitly that this is a general repair:
when a subproblem's summary is too coarse for its parent, widen the return value rather than
deepening the recursion.

### Grandchildren are allowed, so the answer is not level-alternating

Worth internalising with a concrete number: on a perfect tree of all 7s with 7 nodes, taking
the root plus all four leaves is `7 + 28 = 35`, while the best whole level is `4 · 7 = 28`. Any
mental model based on "colour the levels" is wrong from the start.

### `n <= 10^4` with no shape guarantee

Two consequences. First, the algorithm must be `O(n)`. Second, if you write it recursively —
which you should, because it is by far the clearest — you have to be able to say what happens on
a 10,000-deep chain. In Python, the answer is `RecursionError`, and knowing that is a point in
your favour, not against you.

---

# 5. Brute-Force Approach

## Intuition

At every node there are exactly two choices, and they are mutually exclusive:

- **Rob this node.** Then both children are off-limits. But the four grandchildren are free, so
  recurse on `node.left.left`, `node.left.right`, `node.right.left`, `node.right.right`.
- **Skip this node.** Then each child is unconstrained by us, so recurse on `node.left` and
  `node.right`.

Take the larger of the two. This is a direct transcription of the rules and needs no insight at
all, which is exactly what makes it the right baseline.

## Algorithm

1. If the node is `None`, return 0.
2. Compute `rob_here = node.val` plus, for each existing child, the recursive answers for that
   child's two children (the grandchildren of `node`).
3. Compute `skip_here` as the recursive answer for `node.left` plus the recursive answer for
   `node.right`.
4. Return `max(rob_here, skip_here)`.

## Python Code

```python
from typing import Optional


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right


class BruteForceSolution:
    def rob(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0

        # Option 1: rob this house, skip both children, recurse on the
        # four grandchildren.
        rob_here = root.val
        for child in (root.left, root.right):
            if child is not None:
                rob_here += self.rob(child.left) + self.rob(child.right)

        # Option 2: skip this house; each child is then free.
        skip_here = self.rob(root.left) + self.rob(root.right)

        return max(rob_here, skip_here)
```

## Time Complexity

This one is worth deriving properly, because the answer depends on the tree's shape and the two
extremes look nothing alike.

**On a path** (every node has exactly one child — a legal input at `n = 10^4`). Let `T(d)` be the
number of calls on a chain of `d` nodes. The skip branch recurses on the single child, a chain
of `d - 1`; the rob branch recurses on the single grandchild, a chain of `d - 2`. So

```text
T(d) = T(d - 1) + T(d - 2) + O(1)
```

which is the **Fibonacci recurrence**, giving `T(d) = Θ(φ^d)` with `φ = (1 + √5)/2 ≈ 1.618`.
Counting calls in the verification script for chains of length 2 to 21 gives
`7, 13, 23, 39, 65, 107, …, 92733`, and the ratio of consecutive terms measures **1.6181** —
the golden ratio, as predicted. At `d = 10^4` that is roughly `10^2090` calls. Not slow;
impossible.

**On a perfect binary tree** of height `h`, with `n = 2^h - 1` nodes. Each call spawns two calls
on subtrees of height `h - 1` (skip branch) and four on subtrees of height `h - 2` (rob branch):

```text
C(h) = 2·C(h - 1) + 4·C(h - 2)
```

The characteristic equation `x² = 2x + 4` has positive root `x = 1 + √5 ≈ 3.236`, so
`C(h) = Θ(3.236^h)`. Measured counts for `h = 2 … 12` are
`11, 35, 115, 371, 1203, 3891, 12595, 40755, 131891, 426803, 1381171`, with consecutive ratio
**3.2361** — again exactly as derived. Since `n ≈ 2^h`, we have `h ≈ log₂ n`, so

```text
C = Θ(n^(log₂ 3.236)) = Θ(n^1.694)
```

So on balanced trees the brute force is polynomial but clearly superlinear: at `h = 12`
(4095 nodes) it makes **1,381,171** calls where the optimal makes 8,191 — a factor of 169, and
that factor grows as `n^0.694`.

Summarising honestly: **`Θ(φ^n)` in the worst case (a path), `Θ(n^1.694)` on a balanced tree.**

## Space Complexity

**`O(h)`** for the recursion stack, where `h` is the height — `O(log n)` balanced, `O(n)` for a
path. No heap allocation beyond the frames.

## Why This Approach Is Too Slow / Not Ideal

The waste is very specific and easy to point at. Consider node `v` and its grandchild `g` (say
`g = v.left.left`):

- `rob(v)`'s **rob branch** calls `rob(g)` directly.
- `rob(v)`'s **skip branch** calls `rob(v.left)`, whose own **skip branch** calls `rob(g)` again.

So every grandchild subtree is solved **twice** for every node above it, and those duplications
compound multiplicatively as you descend. `rob(g)` is not just called twice — it is called twice
by each of the (exponentially many) call chains that reach it.

Notice what causes it: the rob branch has to *skip over* the children to get at the
grandchildren, and the only way it can express "the child was not taken" is by physically not
calling the child. That is the structural flaw. The recursion reaches two levels down because
its return value cannot express a condition.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Exactly the grandchild overlap described above. Write `S(u)` for "solve the subtree rooted at
`u`". In the brute force, `S(u)` is invoked once from `u`'s parent's skip branch and once from
`u`'s grandparent's rob branch. Each of those invocations is itself duplicated by whatever is
above it, so the number of times `S(u)` runs grows exponentially with `u`'s depth.

Concretely on a chain `v1 → v2 → v3 → v4 → …`: `rob(v3)` is called by `rob(v1)` (grandchild jump)
and by `rob(v2)` (child call). `rob(v2)` is called by `rob(v1)`. So `rob(v3)` runs twice for one
call of `rob(v1)`, `rob(v4)` runs three times, `rob(v5)` five times — the Fibonacci numbers,
which is precisely the recurrence we derived.

## What information do I wish I had?

There are two different wishes here, and they lead to two different fixes of very different
quality.

**Wish A — "I wish I could remember answers I've already computed."**
This is memoisation, and it does work. But it has a subtlety that the interviewer will probe:
*what is the memo key?*

- **Keying on `node.val` is wrong.** Values repeat freely — up to `10^4` nodes drawn from
  `10^4 + 1` possible values, and the official Example 1 (`[3,2,3,null,3,null,1]`) already has
  three nodes valued 3 with completely different subtrees. Two distinct subtrees whose roots
  happen to share a value would be merged and one of them would get the other's answer.
- **Keying on the node object is right**, and it is right for a reason worth stating: `TreeNode`
  does not override `__eq__` or `__hash__`, so Python falls back to identity — `hash(node)` is
  derived from `id(node)` and equality is `is`. That is exactly the semantics we want, and it is
  a property of the default object model, not something to leave implicit. (`id(node)` works too,
  provided the tree keeps every node alive, which it does.)
- **Keying on a path string like `"LRL"` is correct but quietly quadratic.** Building the key
  costs `O(depth)` per node, so on a chain the memo alone turns an `O(n)` algorithm into
  `O(n²)` — `10^8` character operations at `n = 10^4`.

With an identity key, each node's answer is computed once and each computation does `O(1)` work
plus up to six memo lookups, so the memoised version really is `O(n)` time and `O(n)` space:

```python
class MemoSolution:
    def rob(self, root: Optional[TreeNode]) -> int:
        best_from = {}  # TreeNode object -> best total for that subtree

        def solve(node: Optional[TreeNode]) -> int:
            if node is None:
                return 0
            if node in best_from:        # keyed on identity, never on node.val
                return best_from[node]

            rob_here = node.val
            for child in (node.left, node.right):
                if child is not None:
                    rob_here += solve(child.left) + solve(child.right)
            skip_here = solve(node.left) + solve(node.right)

            best_from[node] = max(rob_here, skip_here)
            return best_from[node]

        return solve(root)
```

It is correct and it passes. But it is a patch, not an insight — it accepts the flawed recursion
shape and papers over the duplication with a dictionary.

**Wish B — "I wish the child would tell me more than one number."**
Go back to *why* the brute force reaches down to grandchildren: because when the parent is
robbed, it needs "the best from the child's subtree **conditioned on the child not being
taken**", and a single return value cannot express a condition. So change the return value.

> Let every node return **two** numbers: the best total for its subtree assuming the node
> **is** taken, and the best total assuming it **is not**.

That single change makes the grandchild jump unnecessary, because "child not taken" is now
something the child hands us directly.

## What data structure or technique provides that?

A **post-order DFS returning a tuple**. No dictionary, no hashing, no key question, no mutation
of the input. Each node computes its pair from its two children's pairs:

```text
rob_this  = node.val + left_skip + right_skip
skip_this = max(left_rob, left_skip) + max(right_rob, right_skip)
```

Read each line back against the rules to check it:

- If we take `node`, neither child may be taken, so we must use each child's `skip` figure —
  and `left_skip` already contains the optimal choice for everything *below* the left child,
  grandchildren included. The grandchildren need no explicit mention.
- If we skip `node`, each child is completely free, so each contributes the better of its two
  options. Crucially the `max` is taken **per child**, not over the two whole sums: the left and
  right subtrees are vertex-disjoint with no edge between them, so their decisions never
  interact and we may optimise each independently.

The base case is `None → (0, 0)`: an empty subtree yields nothing either way, and returning
`(0, 0)` rather than a special sentinel means the parent's arithmetic needs no null checks at
all.

## What complexity does that remove?

It removes the branching entirely. Every node is now the argument of exactly one call, and each
call does two comparisons and three additions.

```text
Θ(φ^n) worst case  →  Θ(n)
Θ(n^1.694) balanced →  Θ(n)
```

Against the memoised version the asymptotics tie at `O(n)`, but the pair version wins on every
other axis: `O(h)` space instead of `O(n)`, no hashing constant, no key-correctness question,
and a base case that is one line instead of a nest of `child is not None` guards. That is what
"the right shape" looks like as opposed to "patched".

---

# 7. Optimal Approach

## Core Idea

One post-order traversal. Each call returns the pair `(rob_this, skip_this)` for its subtree.
Combine the children's pairs with the two recurrences above. The answer is `max` of the root's
pair.

## Why This Works

The justification has two halves.

**The two-number summary is exactly sufficient.** The subtree rooted at `v` connects to the rest
of the tree through exactly one edge: `v`–`parent(v)`. The only way anything outside can
constrain anything inside is by forbidding `v` itself. So the outside world's influence on the
subtree is one bit — "is `v` taken?" — and conditioning on that bit renders the subtree's
optimisation completely independent of everything else. Two numbers is therefore not a heuristic
choice; it is precisely the amount of state the interface between subtree and parent can carry.
One number is too few (it cannot answer the conditional question) and three would be redundant
(there is no third condition to ask about).

**Optimal substructure holds.** Fix `v` and partition the valid selections of `v`'s subtree into
those containing `v` and those not:

- *Containing `v`:* both children are excluded, and the remainders of the left and right subtrees
  can be chosen independently — they are vertex-disjoint and the only path between them runs
  through `v`, so no edge joins them. Maximising a sum of independent terms means maximising each
  term, giving `v.val + left_skip + right_skip`.
- *Not containing `v`:* each child faces no constraint from above, so each subtree is maximised
  on its own: `max(left_rob, left_skip) + max(right_rob, right_skip)`.

Every valid selection lands in exactly one class, so the maximum over the subtree is the max of
the two, and at the root that is the answer.

Non-negativity is not actually needed for correctness — `skip_this` is a max that always has the
"take nothing below" option available, so the recurrences remain correct for negative values,
where the answer would simply be allowed to reach 0 by robbing nothing.

## Invariant

**When `best(v)` returns, `best(v)[0]` is the maximum total achievable within `v`'s subtree over
all valid selections that include `v`, and `best(v)[1]` is the maximum over all valid selections
that exclude `v`. Both are finalised, and both were computed only after `best(v.left)` and
`best(v.right)` had already returned their own finalised pairs.**

The post-order ordering is the operative part: a node's pair is never read before it is written,
and never written twice.

---

# 8. Step-by-Step Optimal Algorithm

1. Define a helper `best(node)` returning a two-tuple `(rob_this, skip_this)`.
2. If `node` is `None`, return `(0, 0)` immediately. This is the base case and it must come
   before any attribute access.
3. Recurse **first**: `left_rob, left_skip = best(node.left)` and
   `right_rob, right_skip = best(node.right)`. Nothing can be computed until both children have
   reported.
4. `rob_this = node.val + left_skip + right_skip` — taking this node forces both children out,
   but everything from the grandchildren downward is already folded into the children's `skip`
   figures.
5. `skip_this = max(left_rob, left_skip) + max(right_rob, right_skip)` — take the better option
   for each child **separately**.
6. Return `(rob_this, skip_this)`.
7. At the top level, call `best(root)` **once**, store it, and return the larger of its two
   components. `max(best(root))` does this in one expression because `max` of a two-tuple is the
   larger element.

---

# 9. Optimal Python Solution

```python
from typing import Optional, Tuple


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right


class Solution:
    def rob(self, root: Optional[TreeNode]) -> int:
        def best(node: Optional[TreeNode]) -> Tuple[int, int]:
            """Return (rob_this_node, skip_this_node) for this subtree."""
            if node is None:
                return 0, 0

            left_rob, left_skip = best(node.left)
            right_rob, right_skip = best(node.right)

            # Robbing this node forbids robbing either child.
            rob_this = node.val + left_skip + right_skip
            # Skipping it leaves each child free to choose independently.
            skip_this = max(left_rob, left_skip) + max(right_rob, right_skip)

            return rob_this, skip_this

        return max(best(root))
```

---

# 10. Optimal Complexity

## Time Complexity

**`Θ(n)`**, where `n` is the number of nodes.

Derived by counting calls rather than asserting. `best(v)` calls `best` exactly once on
`v.left` and once on `v.right`. Every non-root node is the child of exactly one node, so every
node is the argument of exactly one call; the root gets its one call from the top level. In
addition, each empty child slot produces one `None` call. A binary tree with `n` nodes has `2n`
child slots of which `n - 1` are occupied, so there are `n + 1` empty slots. Total calls:

```text
n + (n + 1) = 2n + 1
```

The verification script asserts exactly this for trees of 1, 2, 5, 17, 40 and 63 nodes. Each
call does at most two comparisons, three additions and one tuple construction — all `O(1)`, with
no loops and no allocation that scales. So the total is `Θ(n)`, with a small and very predictable
constant. At `n = 10^4` that is 20,001 calls.

## Space Complexity

**`O(h)` auxiliary**, where `h` is the height of the tree: one frame per node on the current
root-to-node path, each holding four ints and a tuple.

- Balanced tree: `h = Θ(log n)`, so about 14 frames at `n = 10^4`.
- Path: `h = n`, so `O(n)` — 10,000 frames.

That worst case is not merely a bound, it is a practical failure. **CPython's default recursion
limit is 1000**, so a 10,000-node chain raises `RecursionError` before the algorithm finishes.
The verification script asserts this happens on a 5,000-node chain and then confirms that
`sys.setrecursionlimit(30000)` lets the same input through, and that the iterative version in
section 21 handles it with the default limit untouched.

Worth saying out loud in an interview: "This is `O(h)` stack, and since the tree can be a path
at `n = 10^4`, in Python I'd either raise the recursion limit or write the traversal iteratively.
In C++ or Java the default stack usually survives 10,000 frames, so it is a language-specific
concern rather than an algorithmic one."

---

# 11. Why Is This Optimal?

**In time, yes, with a real lower-bound argument.** Any correct algorithm must read the value of
every node. Suppose an algorithm produces the right answer without reading node `u`'s value. Run
it on two inputs identical except that `u` holds 0 in one and `M = 10^4` in the other, on a tree
whose other values sum to less than `M`. In the second input, every optimal selection must
include `u` (otherwise the total is below `M`, while `{u}` alone achieves `M`), so the answer is
at least `M`; in the first, the answer is at most the sum of the others, which is below `M`. The
answers differ, but the algorithm never read the one cell that differs, so it returns the same
number for both — contradiction. Hence `Ω(n)` reads are necessary, and our algorithm is `Θ(n)`.

**In space, the claim is weaker and should be stated as such.** `O(h)` is what a recursive
post-order costs, and the iterative version trades it for `O(n)` heap. Neither is forced by the
problem: a `O(1)`-extra-space traversal is possible in principle if you are allowed to
temporarily rewrite child pointers (Morris-style link reversal) or if nodes carry parent
pointers, and you could then store each node's pair in the node itself. That is a real technique
but not an interview answer here, and it mutates the input. So: **this is the standard
interview-optimal solution**, time-optimal by the argument above, with a space cost that is the
normal price of a tree traversal rather than a proven lower bound.

---

# 12. Correctness Reasoning

**By structural induction on subtree size.**

*Base case.* `best(None) = (0, 0)`. The empty subtree contains no houses, so the maximum
achievable is 0 whether or not the (nonexistent) root is taken. Returning `(0, 0)` also makes the
parent's arithmetic correct without special cases: `node.val + 0 + 0` for a leaf's `rob_this`,
and `max(0, 0) + max(0, 0) = 0` for a leaf's `skip_this`.

*Inductive step.* Assume `best(v.left)` and `best(v.right)` satisfy the invariant of section 7.
Partition the valid selections `S` of `v`'s subtree:

- **`v ∈ S`.** Then `v.left ∉ S` and `v.right ∉ S`, by the parent-child rule. What remains is a
  valid selection of the left subtree excluding `v.left`, plus a valid selection of the right
  subtree excluding `v.right`. Conversely, any such pair combines with `v` into a valid `S` —
  the only new edges introduced are `v`–`v.left` and `v`–`v.right`, and both children are
  excluded, and no edge joins the left subtree to the right subtree because every path between
  them passes through `v`. So the two sides may be maximised independently, and the best is
  `v.val + left_skip + right_skip` — which is exactly `rob_this`.
- **`v ∉ S`.** Then neither child is constrained by `v`, and again the two subtrees are
  independent. The best is `max(left_rob, left_skip) + max(right_rob, right_skip)` — exactly
  `skip_this`.

Both classes are non-empty and every valid `S` belongs to exactly one, so the invariant holds at
`v`, and `max(rob_this, skip_this)` is the unconstrained optimum for `v`'s subtree.

**Why `max` per child rather than `max` of the sums.** It is tempting to write
`max(left_rob + right_rob, left_skip + right_skip)`, and it is wrong: it forces both children to
make the same choice. Counterexample, verified in the script: root 0, left child 5 (a leaf),
right child 1 whose own child is 10. The correct `skip_root` is `max(5, 0) + max(1, 10) = 15`,
achieved by robbing the left child and skipping the right one. The buggy expression gives
`max(5 + 1, 0 + 10) = 10`. The left and right subtrees genuinely have no edge between them, so
nothing couples their decisions.

**Termination.** Every recursive call is on a strictly smaller subtree, and every branch of the
tree bottoms out at `None`, which returns without recursing.

**Where the answer comes from.** `best(root)` returns the two conditional optima for the whole
tree; the root has no parent, so neither condition is externally imposed, and the unconstrained
answer is the larger of the two.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single node | `[5]` → `5` | Returning 0 because "the root is always skipped"; or crashing on `root.left.left` | `best(None)` gives `(0, 0)` twice, so `rob_this = 5`, `skip_this = 0`, answer 5 |
| Root beats both children | `[5, 1, 3]` → `5` | A greedy that always prefers more houses over more money | `rob_this = 5`, `skip_this = 1 + 3 = 4`; the `max` picks 5 |
| Children beat root | `[2, 1, 3]` → `4` | A greedy that always takes the root | `rob_this = 2`, `skip_this = 4` |
| Root **plus grandchildren** wins | `[10, 9, 9, 8, 8, 8, 8]` → `42` | Believing you must alternate whole levels, or that a node blocks its grandchildren | Each child's `skip` is `8 + 8 = 16`, so `rob_root = 10 + 16 + 16 = 42` against `skip_root = 32` |
| Only-child chains (missing sibling) | `[4, 1, null, 2, null, 3]` → `7` | `AttributeError` from `node.left.left` when `node.left` is `None` | The `None` guard is the first statement, so every missing child returns `(0, 0)` uniformly |
| Mixed choices across siblings | `[0, 5, 1, null, null, null, 10]` → `15` | Writing `max(left_rob + right_rob, left_skip + right_skip)`, which returns 10 | The `max` is taken independently for each child, so the left is robbed and the right is skipped |
| All values zero | `[0, 0, 0, 0, 0, 0, 0]` → `0` | Sentinels like `-1` used for "unset", which would leak into the sum | Arithmetic only; 0 is a perfectly ordinary value, never a sentinel |
| Deep chain at max `n` | 10,000-node left spine | `RecursionError` at depth ~1000 in Python | The algorithm is still `Θ(n)`; the *implementation* needs a raised recursion limit or the iterative version of section 21 |

---

# 14. Dry Run the Optimal Solution

Official Example 2: `root = [3, 4, 5, 1, 3, null, 1]`, expected `9`.

```text
          3
        /   \
       4     5
      / \      \
     1   3      1
```

Post-order visits leaves first. Each row shows one return of `best(...)`:

| # | node | left pair | right pair | `rob_this` | `skip_this` | returns |
| - | ---- | --------- | ---------- | ---------: | ----------: | ------- |
| 1 | `1` (under 4) | `(0,0)` | `(0,0)` | `1 + 0 + 0 = 1` | `0 + 0 = 0` | `(1, 0)` |
| 2 | `3` (under 4) | `(0,0)` | `(0,0)` | `3 + 0 + 0 = 3` | `0 + 0 = 0` | `(3, 0)` |
| 3 | `4` | `(1,0)` | `(3,0)` | `4 + 0 + 0 = 4` | `max(1,0) + max(3,0) = 4` | `(4, 4)` |
| 4 | `1` (under 5) | `(0,0)` | `(0,0)` | `1 + 0 + 0 = 1` | `0 + 0 = 0` | `(1, 0)` |
| 5 | `5` | `(0,0)` | `(1,0)` | `5 + 0 + 0 = 5` | `max(0,0) + max(1,0) = 1` | `(5, 1)` |
| 6 | `3` (root) | `(4,4)` | `(5,1)` | `3 + 4 + 1 = 8` | `max(4,4) + max(5,1) = 9` | `(8, 9)` |

`max(8, 9) = 9`. The robbed set is `{4, 5}` — both of the root's children, which is why the root
had to be skipped even though robbing it would have unlocked all four grandchildren (worth only
`1 + 3 + 1 = 5`).

Row 3 is the row to stare at: node `4` reports `(4, 4)` — a tie. Its `skip_this` of 4 comes from
its two leaf children `1 + 3`, and that is what row 6 feeds into `rob_this = 3 + 4 + 1 = 8`. If
`best` had returned a single number (4) instead of the pair, row 6 could not have distinguished
"4 by taking node 4" from "4 by taking its children", and would have had no way to compute
`rob_this` correctly.

---

# 15. How I Would Explain This While Coding

> "The obvious recursion is: rob this node and jump to the four grandchildren, or skip it and
> recurse on the two children, take the max. That's correct, and on a chain it satisfies
> `T(d) = T(d−1) + T(d−2)`, so it's Fibonacci — exponential. The reason it's exponential is that
> each grandchild gets solved twice, once directly from the rob branch and once through the
> child's skip branch.
>
> I could memoise it, and I'd have to key the memo on the node object, not on `node.val`, since
> values repeat. But there's a cleaner fix. The only reason the recursion has to reach down two
> levels is that when I rob a node, I need to know the child's best answer *given the child
> isn't taken* — and a single return value can't say that. So I'll return two numbers instead:
> the best for this subtree if I take this node, and the best if I don't.
>
> Then the recurrences write themselves. Take the node: I have to use each child's 'skip'
> number, plus this node's value. Skip the node: each child does whatever is best for it, so I
> take a max per child and add them. The max is per child, not over the two whole sums — the two
> subtrees don't share an edge, so their decisions are independent.
>
> Base case is `None` returning `(0, 0)`, which keeps the parent's arithmetic free of null
> checks. Every node is visited exactly once and does constant work, so it's `O(n)` time and
> `O(h)` stack. One caveat: the tree can be a 10,000-node path, and Python's recursion limit is
> 1000, so for that input I'd write the traversal with an explicit stack."

---

# 16. How I Should Code It in an Interview

1. Write the nested helper `best(node)` and say what its two return values mean **before** you
   write the body. The names `rob_this` and `skip_this` do most of the explaining for you.
2. **`if node is None: return 0, 0` as the very first statement.** Any attribute access before
   this guard is a crash waiting for the first one-child node.
3. **Recurse on both children before computing either result.** This is post-order; the whole
   method depends on the children's pairs already existing.
4. Unpack into four named locals — `left_rob, left_skip, right_rob, right_skip`. Writing
   `best(node.left)[1]` inline is how you end up calling `best` twice on the same child and
   silently reintroducing exponential behaviour.
5. `rob_this` adds the children's **skip** values, never their best values.
6. `skip_this` takes `max` **per child**, then adds. Say why out loud: the two subtrees are
   disjoint and edge-free between them, so their choices don't interact.
7. `return max(best(root))` — one call, and `max` of a two-tuple picks the larger element.

Order-of-operations traps that actually bite here:

> **Guard `None` first, recurse second, compute third.** Reversing any two of these produces a
> different bug: computing before recursing gives you nothing to add; touching `.val` before the
> guard crashes on any missing child.
>
> **Call `best(root)` exactly once.** Writing
> `return max(best(root)[0], best(root)[1])` runs the entire traversal twice. It still passes,
> and it is exactly the kind of thing an interviewer notices and asks about.
>
> **`rob_this` uses `left_skip`, not `max(left_rob, left_skip)`.** The whole point of the pair is
> that the rob branch is *forced* into the child's skip figure. Using the max there quietly
> permits robbing a parent and its child.
>
> **Do not mutate the tree to cache results** (e.g. `node.dp = ...`) unless you have asked. It
> works, but it is a side effect on the caller's data structure and some interviewers will treat
> it as a mark against you.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
root = [3,2,3,null,3,null,1]
Expected: 7  (root 3 + grandchildren 3 + 1)
The official case where robbing the root wins. Catches a solution that never considers taking
the root, and catches a rob branch that forgets to add the children's skip values.
```

```text
root = [3,4,5,1,3,null,1]
Expected: 9  (children 4 + 5)
The official case where skipping the root wins. Catches a greedy that always takes the root,
and confirms the two branches are actually being compared rather than one being hardcoded.
```

```text
root = [5]
Expected: 5
Single node. Catches an implementation that returns 0 for a leaf, and any code that touches
node.left.left without a null guard.
```

```text
root = [0,5,1,null,null,null,10]
Expected: 15  (left child 5 + right grandchild 10)
The siblings-choose-differently case. Catches skip_this written as
max(left_rob + right_rob, left_skip + right_skip), which returns 10 here.
```

```text
root = [10,9,9,8,8,8,8]
Expected: 42  (root 10 + all four grandchildren)
Catches any level-alternating mental model and confirms a node does not block its grandchildren.
Also catches rob_this using max(child_rob, child_skip) instead of child_skip.
```

```text
root = a left spine of 10,000 nodes, all values 1
Expected: 5000
The depth case. In Python this is the input that raises RecursionError with the default limit;
it is the test that tells you whether you need setrecursionlimit or the iterative version.
```

---

# 18. Common Interview Mistakes

- **Returning one number per subtree and trying to combine it at the parent.** The single most
  common conceptual error. The parent cannot use "best from this subtree" in its rob branch
  because that best may already include the child. Either widen the return value or reach down
  to grandchildren — there is no third option.
- **Assuming the answer alternates whole levels.** Counterexample verified in the script: root 1,
  left child 2, right child 3, and 3 has a child 4. Level sums are 1, 5, 4, so the best whole
  level (or union of alternating levels) is 5, but taking the left child 2 and the grandchild 4
  gives 6.
- **Memoising on `node.val`.** Values repeat by construction — Example 1 alone has three nodes
  valued 3 — so distinct subtrees collide and one inherits the other's answer.
- **Memoising on a root-to-node path string.** Correct but `O(depth)` per key, which is `O(n²)`
  on a chain: `10^8` operations at the constraint limit.
- **Writing `skip_this = max(left_rob + right_rob, left_skip + right_skip)`.** Forces both
  children into the same decision; fails on `[0,5,1,null,null,null,10]`.
- **Writing `rob_this = node.val + max(left_rob, left_skip) + max(right_rob, right_skip)`.**
  Permits robbing a node and its child — it does not even respect the problem's only rule.
- **Calling `best(root)` twice** to read the two components, doubling the traversal.
- **Claiming `O(n)` for the un-memoised grandchild recursion.** It is `Θ(φ^n)` on a path. If you
  say `O(n)`, be ready to show that each node is visited once — which is only true after the fix.
- **Ignoring the recursion depth.** `n <= 10^4` with no balance guarantee is a deliberate
  constraint. Mentioning it unprompted is worth real credit; being surprised by it is not.
- **Forgetting the `None` base case and instead special-casing leaves.** It works but doubles the
  number of branches, and leaves are where the off-by-one mistakes cluster.

---

# 19. Pattern Recognition

## Main Pattern

**Tree DP via post-order DFS returning a small state vector.**

The recipe: identify the finite set of conditions the parent could impose on a child, return one
number per condition, and combine the children's vectors in `O(1)` at each node. Here the parent
can impose exactly one condition ("you are forbidden"), so the vector has two entries.

## What clues should make me think of it?

- A constraint stated between a node and its **immediate neighbour** in a tree — "no two
  adjacent", "no two consecutive", "a parent and child cannot both …".
- The obvious recursion needs to reach past a level (to grandchildren, or to `i - 2`) in order to
  express a condition it cannot return. That reach-past is the signature of a missing state
  dimension.
- The question asks for an optimum over the whole tree, and the tree structure means subproblems
  are vertex-disjoint, so their optima add rather than interfere.
- `n` is large enough that each node must be settled once.

## When should I NOT use this pattern?

- **When the graph has cycles.** Maximum-weight independent set is NP-hard on general graphs
  precisely because subproblems stop being disjoint. If the input is a graph rather than a tree,
  this approach does not merely get slower — it stops being correct as a decomposition. (On
  bipartite graphs there is a different route, via König's theorem and max-flow.)
- **When the constraint reaches further than one edge.** "No two chosen nodes within distance 2"
  needs three states per node (distance to the nearest chosen ancestor: 0, 1, or ≥2), and the
  state count grows with the reach.
- **When the state depends on something global**, such as a budget on how many houses may be
  robbed. Then the state becomes `(node, taken?, count)` and you are doing tree knapsack —
  still tree DP, but `O(n·k)` or `O(n²)` with a very different merge step.

## Related pattern

*House Robber I* is this same two-state DP along a line: `take[i] = nums[i] + skip[i-1]`,
`skip[i] = max(take[i-1], skip[i-1])`. Read side by side, the tree version is visibly the same
recurrence with "the previous element" replaced by "each child" and addition over children.
*House Robber II* adds a circle and is solved by running the linear version twice, once with the
first house excluded and once with the last. That "a circular problem is a small number of
non-circular problems" move recurs in *Maximum Sum Circular Subarray* (problem 61 in this list),
though there the two cases are "the answer wraps" and "it does not" rather than two exclusions.

Structurally, the closest cousin in the tree family is **Binary Tree Maximum Path Sum**: also a
post-order DFS, also returning a *restricted* quantity (best downward path) rather than the
answer, because the unrestricted quantity is not composable at the parent. Recognising "the
recursion must return something other than the answer" is the transferable skill.

---

# 20. Interview Follow-Ups

**"Return the houses you rob, not just the total."**
Run the same DFS to compute all the pairs, then walk down from the root carrying one bit: at the
root, take it if `rob_root > skip_root`. If a node is taken, both children are forced to their
skip branch; if it is skipped, each child independently takes whichever of its two numbers is
larger. `O(n)` for the second pass. Storing the pair per node costs `O(n)` memory, which is the
price of reconstruction.

**"What if the tree is n-ary instead of binary?"**
The recurrences generalise cleanly:
`rob = node.val + sum(skip_c for c in children)` and
`skip = sum(max(rob_c, skip_c) for c in children)`. Still `Θ(total nodes)` because each node's
work is proportional to its child count and those sum to `n - 1`.

**"What if node values could be negative?"**
Everything still works. `skip_this` always has "take nothing below" available as an option, so
each conditional optimum is at least 0, and a globally negative tree yields 0 — which is the
right answer for "maximum money", since robbing nothing is allowed.

**"What if the rule forbade grandparent-grandchild pairs too?"**
Two states are no longer enough. Track the distance from the node to the nearest chosen ancestor,
capped at 2 — three states — and the merge rules follow from the same case analysis. The general
principle: the number of states equals the reach of the constraint plus one.

**"What if it were a general graph rather than a tree?"**
Maximum-weight independent set is NP-hard. On a tree it is linear; on a bipartite graph it is
polynomial via maximum matching and König's theorem; in general you fall back to branch and
bound or an approximation. Being able to name where the tractability boundary sits is a good
answer.

**"Your solution recurses 10,000 deep. What do you do?"**
Either `sys.setrecursionlimit` with a larger value (and, in production, a thread with a larger
stack), or convert to the explicit-stack version in section 21. State the tradeoff: the
iterative version moves the `O(h)` stack cost onto the `O(n)` heap.

**"How does this relate to House Robber I?"**
Same two-state DP; the line is just a tree where every node has one child. Saying that
explicitly, and showing that `T(d) = T(d−1) + T(d−2)` in the brute force of *both* problems, is
a strong close.

---

# 21. Alternative Optimal Approach

**Iterative post-order with an explicit stack.** Worth knowing for exactly one reason: it removes
the `RecursionError` on deep trees.

The trick is that you do not need a genuine post-order traversal algorithm. Push the root, and
repeatedly pop and record while pushing both children. That produces a root-then-children order;
**reversing it** yields a sequence in which every node appears after both of its children, which
is all the DP needs.

```python
from typing import Optional


class IterativeSolution:
    def rob(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0

        # Root-right-left order; reversing it gives a valid post-order,
        # i.e. every node appears after both of its children.
        visit_order = []
        stack = [root]
        while stack:
            node = stack.pop()
            visit_order.append(node)
            if node.left is not None:
                stack.append(node.left)
            if node.right is not None:
                stack.append(node.right)

        pair = {}  # TreeNode -> (rob_this, skip_this)
        for node in reversed(visit_order):
            left_rob, left_skip = pair.get(node.left, (0, 0))
            right_rob, right_skip = pair.get(node.right, (0, 0))
            pair[node] = (
                node.val + left_skip + right_skip,
                max(left_rob, left_skip) + max(right_rob, right_skip),
            )

        return max(pair[root])
```

- Time: **`Θ(n)`** — two linear passes, with dictionary operations that are `O(1)` expected.
- Space: **`O(n)`** — the visit list and the pair dictionary, both `n` entries, on the heap
  instead of the call stack.

Note `pair.get(node.left, (0, 0))` handles both "child is `None`" and "child not yet computed"
with the same default; the reversed ordering guarantees the second case never occurs. The
verification script runs this on a 5,000-node chain with the default recursion limit and it
completes, while the recursive version raises on the same input.

Which to present: lead with the recursive one — it is shorter, it reads like the recurrence, and
it is what the interviewer wants to see. Offer this when depth comes up. The memoised
single-value version from section 6 is a third option, but it is strictly worse than the pair
version on space and clarity, so it belongs in the narrative rather than in the final answer.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Tree DP — post-order DFS returning `(take, skip)` per node
**Brute Force:** At each node, rob it and recurse on the four grandchildren, or skip it and
recurse on the two children
**Brute Time:** `Θ(φ^n)` on a path (`T(d)=T(d−1)+T(d−2)`, measured ratio 1.618); `Θ(n^1.694)`
on a balanced tree (`C(h)=2C(h−1)+4C(h−2)`, measured ratio 3.236)
**Bottleneck:** Each grandchild subtree is solved twice — once via the rob branch's jump, once
via the child's own skip branch — and the duplication compounds with depth
**Key Insight:** The recursion reaches down two levels only because one return value cannot say
"best *given this node is not taken*". Return two numbers and the jump disappears
**Optimal Algorithm:** `rob = val + left_skip + right_skip`;
`skip = max(left_rob, left_skip) + max(right_rob, right_skip)`; base `None → (0, 0)`;
answer `max(best(root))`
**Optimal Time:** `Θ(n)` — exactly `2n + 1` calls, `O(1)` work each
**Optimal Space:** `O(h)` stack — `O(log n)` balanced, `O(n)` on a path
**Invariant:** `best(v)` returns (max over selections including `v`, max over selections
excluding `v`), finalised only after both children have returned
**Main Edge Case:** A 10,000-node chain — `Θ(n)` still, but Python's 1000-frame limit means
`setrecursionlimit` or the iterative post-order
**Main Coding Trap:** `skip` takes `max` **per child** and then adds; `max(l_rob+r_rob,
l_skip+r_skip)` wrongly forces both children into the same decision

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
implementations, no notebooks. Searching by title (*House Robber III*), by LeetCode slug
(`house-robber-iii`), by problem number (337) and by normalised filename found nothing.

If an implementation shows up later, the four things to check it against are: (a) does the
helper return two values per node rather than one, or if it memoises a single value, is the memo
keyed on node identity rather than `node.val` — verify with `[3,2,3,null,3,null,1]` returning 7,
where three nodes share the value 3; (b) does `rob_this` add the children's *skip* figures and
`skip_this` take a `max` per child — verify with `[0,5,1,null,null,null,10]` returning 15, which
is the input that separates the per-child `max` from the max-of-sums bug; (c) does it handle a
node with only one child without touching `node.left.left` unguarded — verify with
`[4,1,null,2,null,3]` returning 7; (d) does it call the helper on the root exactly once, and does
it say anything about recursion depth at `n = 10^4`.
