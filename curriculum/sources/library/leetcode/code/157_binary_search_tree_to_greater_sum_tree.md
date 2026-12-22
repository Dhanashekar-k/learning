# Binary Search Tree to Greater Sum Tree

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/binary-search-tree-to-greater-sum-tree
**Topics:** Tree, Depth-First Search, Binary Search Tree, Binary Tree
**Main Pattern:** Reverse in-order traversal (right → node → left) with a running accumulator
**CSV Position:** 157
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed the root of a binary **search** tree. Every node must have its value replaced by

```text
new value = original value + (sum of every original value in the tree that is greater than it)
```

Equivalently: the new value is the sum of all original values **greater than or equal to** the
node's original value. The tree is modified in place and the root is returned.

Details that decide the code:

- **It is a BST, not just a binary tree.** For every node, all values in its left subtree are
  smaller and all values in its right subtree are larger, recursively. That ordering is handed to
  us for free and it is the entire point of the problem — an identical statement about an
  unordered binary tree would be a genuinely different (and harder) exercise.
- **All values are unique** (stated in the constraints), so "greater than" has no tie-breaking
  ambiguity and "greater than or equal, counting myself once" is unambiguous too.
- **Every node changes** except possibly the maximum, whose new value equals its old value because
  nothing is greater than it.
- **The transformation is defined in terms of *original* values.** Once you start overwriting
  values you have destroyed the data the remaining computations depend on, so the order in which
  you read and write matters more here than in most tree problems.
- We return the same root object; the signature is `Optional[TreeNode] -> Optional[TreeNode]` and
  LeetCode checks the mutated tree.
- Constraints: `1 <= number of nodes <= 100`, `0 <= Node.val <= 100`, all values distinct.

The statement notes that this is the same problem as LeetCode 538, *Convert BST to Greater Tree*.

A consequence worth internalising early: **the output is no longer a BST.** If you list the new
values in ascending order of the *original* keys, they are decreasing — each one is a suffix sum
of a list of non-negative numbers. So the algorithm deliberately breaks the invariant of the
structure it is walking, which is fine, but it means you cannot re-run it or rely on the ordering
afterwards.

What makes it interesting: "sum of everything bigger than me" sounds like a query that each node
must issue independently, and `n` independent queries over `n` values is `n²`. The BST ordering
turns all `n` of those queries into a single accumulation, if you walk the tree the right way
round.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the transformation, and say explicitly that "greater" is relative to the **original**
   values.
2. Say the naive version out loud — collect all values, then for each node sum the bigger ones —
   and give its cost.
3. Point out that these `n` sums are nested: they are the suffix sums of the sorted value list.
4. Then connect that to the BST: in-order gives sorted ascending, so the mirror image gives sorted
   descending, and suffix sums of a descending walk are just a running total.
5. Confirm in-place mutation is expected.

Something you could actually say:

> "Each node wants the sum of everything greater than it, plus itself. If I ignore the fact that
> it's a search tree, I'd gather all `n` values and then, for each node, add up the ones that are
> at least as big — that's `O(n²)` and it works, but it throws away the structure I was given.
>
> Now, those `n` sums aren't independent. Sort the values descending and they're just the running
> prefix sums of that sorted list — each one is the previous one plus one more value. So if I
> could visit the nodes in decreasing order of value, I'd only need a single accumulator.
>
> And a BST gives me exactly that: in-order — left, node, right — visits values in increasing
> order, so if I mirror it and go right, node, left, I visit them in decreasing order. One
> traversal, one running total, assign as I go. `O(n)` time, `O(h)` stack. Let me confirm you want
> the tree mutated in place and the same root returned."

---

# 3. Clarifying Questions

- **Should I mutate the tree in place, or build and return a new tree?** LeetCode expects
  in-place, but in real code destroying the caller's data is a design decision, and it changes the
  space complexity from `O(h)` to `O(n)`.
- **Am I guaranteed the input really is a valid BST, or should I validate it?** The whole algorithm
  rests on the ordering; if the ordering can be violated, the one-pass method silently returns
  wrong numbers and I would need the `O(n²)` version or a validation pass.
- **Can the root be `None`?** The constraints say at least one node, but the signature is
  `Optional`, and I want to agree on whether a null-check is required or noise.
- **Is there a constraint on stack depth, or is `O(1)` extra space required?** A skewed tree makes
  recursion depth `Θ(n)`; if that is a concern the answer is an explicit stack or Morris traversal
  rather than recursion.
- **Should the result still satisfy any ordering property?** It will not be a BST afterwards, and I
  want to make sure nothing downstream assumes it is.
- **Is this a one-off transformation, or will values keep changing and be re-queried?** If the tree
  is live and "sum of everything greater than `x`" is a repeated query, the right answer is a
  different one — augment the nodes with subtree sums and answer each query in `O(h)`.

**Which constraints actually decide the algorithm:** at most 100 nodes with values at most 100. The
entire value range is tiny, the total sum cannot exceed `100 × 100 = 10^4`, so there is no overflow
concern even in a fixed-width language, and the `O(n²)` brute force does at most `10^4` operations
— it passes trivially. Recursion depth is bounded by 100 even for a fully skewed tree, well inside
Python's default limit of 1000. So the constraints are not a performance filter at all: the
interviewer is checking whether you *use the BST property*, because that is the only thing
separating a good answer from a mediocre one here. Worth knowing that the twin problem (LeetCode
538) allows up to `10^4` nodes, where a skewed tree would blow Python's recursion limit and the
iterative or Morris version becomes necessary rather than decorative.

---

# 4. What Should I Notice?

### The word "Search" in "Binary Search Tree"

If the problem only said "binary tree", the ordering would have to be discovered — you would have
to collect every value before you could answer anything, and `O(n log n)` (sort, suffix sums, then
a lookup pass) would be the target. The word "search" means the ordering is a *structural
guarantee* you can navigate by. Whenever a problem hands you a BST, the first question to ask is
"what does in-order give me?", because that is the only thing a BST offers that a plain binary
tree does not.

### "Sum of all keys greater than the original key" is a suffix sum

Line the values up in sorted order. The answer for the largest value is itself. The answer for the
second largest is itself plus the largest. The answer for the third is itself plus the previous
answer. Each answer is the previous answer plus one term — these are suffix sums of the sorted
list, which is the classic signature of "one accumulator, one pass" rather than "n independent
computations".

### In-order traversal of a BST is sorted — so reverse in-order is sorted descending

This deserves its own justification rather than being quoted as a fact. Take any node `x`. The BST
property says every value in `left(x)` is `< x.val` and every value in `right(x)` is `> x.val`.
So emitting `left(x)`, then `x`, then `right(x)` emits: all the values smaller than `x` (in sorted
order, by induction on the subtree), then `x`, then all the values larger than `x` (in sorted
order, by induction). Splice those together and the whole sequence is sorted ascending. Reverse
the two recursive calls — `right(x)`, then `x`, then `left(x)` — and every one of those three
pieces is emitted in the opposite order and in the opposite arrangement, so the whole sequence is
sorted **descending**.

That is the observation the problem is built on: descending order is exactly the order in which
the running total is already correct when you arrive at each node.

### Every node's answer depends only on nodes *already visited* in that order

Once you walk in descending order, "the values greater than me" is precisely "the values I have
already seen". No lookahead, no second pass, no auxiliary structure. That is what turns a
per-node query into an accumulator.

### The tree is mutated in place and the root is returned

The signature returns a node, but the grading looks at the tree. So the recursion does not need to
return anything — it is a procedure with a side effect on a shared accumulator, and the outer
function returns `root` unchanged. Candidates who try to make the recursion return a value usually
end up returning the accumulator and then losing track of the root.

### Values are non-negative and at most 100, with at most 100 nodes

Total sum ≤ `10^4`. No overflow anywhere, and a value of `0` is legal — which matters only in that
adding it to the running total leaves the total unchanged, so a node holding `0` ends up with the
sum of the entire tree.

---

# 5. Brute-Force Approach

## Intuition

Ignore the ordering entirely and take the definition literally. First gather every value in the
tree into a list — any traversal will do, since we do not care about order. Then visit every node
again and set its value to the sum of the list entries that are at least as large as that node's
original value.

The two passes are not optional. If you tried to do it in one pass, the values you still need to
read would already have been overwritten by the values you wrote — the transformation is defined
over the original data, so the original data has to be captured before any of it is destroyed.

## Algorithm

1. Walk the tree (pre-order is fine) appending every `node.val` to a list `all_values`.
2. Walk the tree again. At each node:
   1. Save `original = node.val`.
   2. Set `node.val = sum(v for v in all_values if v >= original)`.
   3. Recurse into both children.
3. Return `root`.

Step 2.1 matters: read the node's value into a local *before* assigning to it, or the comparison in
2.2 will be against the value you are in the middle of computing.

## Python Code

```python
from typing import List, Optional


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right


class Solution:
    def bstToGst(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        all_values = []

        def collect(node: Optional[TreeNode]) -> None:
            if node is None:
                return
            all_values.append(node.val)
            collect(node.left)
            collect(node.right)

        collect(root)

        def rewrite(node: Optional[TreeNode]) -> None:
            if node is None:
                return
            original = node.val
            # The node keeps its own value and absorbs every strictly larger one.
            node.val = sum(v for v in all_values if v >= original)
            rewrite(node.left)
            rewrite(node.right)

        rewrite(root)
        return root
```

## Time Complexity

The collecting pass visits each of the `n` nodes once and does `O(1)` work each: **`Θ(n)`**.

The rewriting pass visits each node once, but the work at a node is a full scan of `all_values`,
which is `Θ(n)` — one comparison and possibly one addition per entry. Summed over all nodes that
is `n × Θ(n) = Θ(n²)`.

**Total: `Θ(n²)`.** With `n = 100` that is `10^4` comparisons, which runs instantly — this brute
force *passes* on this problem. The reason to reject it is not the clock.

## Space Complexity

`Θ(n)` for `all_values`, plus `O(h)` for the recursion stack where `h` is the height — `Θ(log n)`
for a balanced tree, `Θ(n)` for a fully skewed one. So `Θ(n)` overall.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste is that **the `n` sums it computes are nested, and it computes each one from
scratch.** Sort the distinct values descending as `v1 > v2 > … > vn`. The answer for `v2` is the
answer for `v1` plus `v2`; the answer for `v3` is the answer for `v2` plus `v3`. Every sum is one
addition away from the previous one, and this code performs a full `n`-element scan for each.

There is a second, more damning objection for an interview: **it never uses the BST property.** It
would produce identical output on an arbitrary binary tree with the same multiset of values. When
an interviewer hands you a structure with an invariant and your solution works equally well without
it, you have almost certainly missed the intended idea. That is a stronger signal than the
complexity here, because at `n = 100` the complexity does not bite.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Consider the tree from Example 1, whose values are `0,1,2,3,4,5,6,7,8`. The brute force computes:

```text
node 8 -> scan all 9 values, keep those >= 8  -> 8
node 7 -> scan all 9 values, keep those >= 7  -> 15
node 6 -> scan all 9 values, keep those >= 6  -> 21
node 5 -> scan all 9 values, keep those >= 5  -> 26
...
```

Each line re-adds every term the line above already added. Computing `15` re-derives the `8` that
was computed one line earlier; computing `21` re-derives the `15`. Across the tree the value `8` is
added nine separate times, `7` is added eight times, and so on — `Θ(n²)` additions to produce `n`
numbers that form a chain where **each is the previous one plus a single new term.**

And the scans themselves are wasteful in a second way: to find "the values `>= 6`" the code
examines all nine values, including the ones it will discard. Filtering `n` values to answer `n`
threshold queries is exactly the shape that sorting is supposed to eliminate.

## What information do I wish I had?

The natural first wish is about the sums:

> "I wish that when I arrive at a node, I already had the sum of everything greater than it, so I
> only need one addition."

That wish is granted by any **descending** enumeration of the values. If I process values from
largest to smallest and keep one accumulator `running_total`, then when I reach value `v` the
accumulator already holds the sum of everything processed so far — which is exactly everything
greater than `v`. Add `v` and I have this node's answer; the accumulator is now correct for the
next node down. `n` answers, `n` additions.

So the wish becomes concrete:

> "I wish I could walk the *nodes* in decreasing order of value."

The cheap way to grant that is sorting: gather the values, sort descending, build a dictionary from
original value to suffix sum, then walk the tree once more and look each node up. That works and is
`O(n log n)` — a real improvement over `Θ(n²)` — but it still ignores the structure, and it needs
`O(n)` extra space for the list and the dictionary.

The better question is: *why am I sorting values that are already ordered?* A BST is a sorted
container. The ordering is not something to reconstruct; it is something to walk.

## What data structure or technique provides that?

**The traversal order itself. No data structure at all.**

In-order traversal — recurse left, visit, recurse right — enumerates a BST's values in ascending
order (section 4 gives the induction). Swapping the two recursive calls to give
**right → node → left** enumerates them in descending order, for exactly the same reason read
backwards. That is a one-line change to the most standard tree traversal there is.

Pair that traversal with a single integer accumulator that lives outside the recursion (a `nonlocal`
variable, or an instance attribute, or a one-element list — any way of sharing mutable state
between the recursive calls), and the algorithm is complete:

```text
visit(node):
    visit(node.right)          # everything larger than node.val
    running_total += node.val  # now running_total = sum of all values >= node.val
    node.val = running_total
    visit(node.left)           # everything smaller than node.val
```

Note what is *not* needed: no list of values, no sort, no dictionary, no second pass, and no
returning of subtree sums up the recursion. The accumulator flows in traversal order, which is
neither top-down nor bottom-up — it threads through the tree in the shape of the sorted sequence.

## What complexity does that remove?

| | work per node | total time | extra space |
| --- | --- | --- | --- |
| brute force | `Θ(n)` scan of all values | `Θ(n²)` | `Θ(n)` list + `O(h)` stack |
| sort + suffix sums + lookup | `O(1)` lookup after `O(n log n)` setup | `Θ(n log n)` | `Θ(n)` list and dict |
| reverse in-order + accumulator | one addition, one assignment | **`Θ(n)`** | `O(h)` stack only |

**`Θ(n²) → Θ(n)`**, and the auxiliary storage collapses from a list of every value to a single
integer. The reason both improvements arrive together is that the BST was already storing the
sorted order — the brute force was paying `Θ(n)` space to rebuild information the input structure
had all along.

---

# 7. Optimal Approach

## Core Idea

Traverse the tree right-subtree first, then the node, then the left subtree, carrying a single
`running_total`. At each node: add the node's current (original) value into the total, then
overwrite the node's value with the total. Return the original root.

## Why This Works

The traversal visits nodes in strictly descending order of their original values. So at the moment
we arrive at a node `x`:

- Every node with a value greater than `x.val` has already been visited, and therefore has already
  been added into `running_total`.
- No node with a value less than `x.val` has been visited yet, so nothing too small has been
  added.

Therefore `running_total` is exactly `Σ { v : v > x.val }` on arrival. Adding `x.val` makes it
`Σ { v : v >= x.val }`, which is the required new value, and assigning it to `x.val` completes the
node.

The ordering also resolves the read-before-write hazard for free. When we read `x.val` it still
holds the original value, because a node is written exactly once, at the instant it is visited, and
no other node's computation ever reads it afterwards — the accumulator carries the information
forward instead.

## Invariant

**Immediately before the line `running_total += node.val` executes for a node `x`, `running_total`
equals the sum of the original values of all nodes whose original value is strictly greater than
`x.val`. Immediately after it, `running_total` equals the sum of all original values greater than
or equal to `x.val`, which is the value `x` must be given.**

Three things follow directly:

- The very first node visited is the tree's maximum (the rightmost node). At that point
  `running_total` is `0` — correct, since nothing is greater — and the maximum's new value is its
  own value.
- The last node visited is the minimum (the leftmost node), and its new value is the sum of every
  value in the tree.
- `running_total` never decreases (values are non-negative), and never needs resetting: it is one
  variable for the whole traversal, not one per subtree. Anyone who initialises it inside the
  recursive function has broken the invariant and will get each subtree summed independently.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `running_total = 0` in the outer function, outside the recursion, so a single copy is
   shared by every call.
2. Define a recursive procedure `visit(node)` that returns nothing and declares `running_total` as
   `nonlocal`:
   1. If `node` is `None`, return immediately.
   2. Call `visit(node.right)` — this processes every value greater than `node.val`.
   3. Add `node.val` to `running_total`. This reads the node's original value, which is still
      intact.
   4. Assign `node.val = running_total`.
   5. Call `visit(node.left)` — this processes every value smaller than `node.val`.
3. Call `visit(root)`.
4. Return `root` (the same object that was passed in; the tree has been mutated).

Steps 2.2 through 2.5 must be in exactly that order. Swapping 2.2 and 2.5 gives ascending order and
computes the wrong function entirely; swapping 2.3 and 2.4 double-counts, as section 16 explains.

---

# 9. Optimal Python Solution

```python
from typing import Optional


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right


class Solution:
    def bstToGst(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        running_total = 0

        def visit(node: Optional[TreeNode]) -> None:
            nonlocal running_total
            if node is None:
                return
            visit(node.right)          # everything in here is larger than node.val
            running_total += node.val  # so by now running_total is the "greater" sum
            node.val = running_total
            visit(node.left)           # everything in here is smaller than node.val

        visit(root)
        return root
```

---

# 10. Optimal Complexity

## Time Complexity

**`Θ(n)`**, where `n` is the number of nodes.

`visit` is called exactly once per node plus once per null child pointer. A binary tree with `n`
nodes has `n + 1` null child slots, so there are `2n + 1` calls in total. Each call does a constant
amount of work outside its recursive calls: one null test, one addition, one assignment, and the
two calls themselves. So the total is `Θ(n)`.

Sharper statement: **each node's value is read exactly once and written exactly once.** No node is
revisited, and no node is inspected on behalf of another node — which is precisely what the brute
force was doing `n` times per node.

## Space Complexity

**`O(h)` auxiliary**, where `h` is the height of the tree — the maximum depth of the recursion
stack. No other storage grows with the input: one integer accumulator, and the mutation happens in
the existing nodes.

- Balanced tree: `h = Θ(log n)`, so `Θ(log n)` — about 7 frames at `n = 100`.
- Fully skewed tree (a sorted-order insertion): `h = n`, so `Θ(n)` — 100 frames here, which is
  fine, but would be `10^4` frames on LeetCode 538's larger limits and would exceed Python's
  default recursion limit of 1000.

The `O(1)`-space alternative is Morris traversal, in section 21.

---

# 11. Why Is This Optimal?

In time, yes, with a defensible lower bound. Every node's original value is a term in the sum that
the minimum node receives, so any correct algorithm must read all `n` values — skipping one would
let an adversary change it and alter the answer at other nodes without the algorithm noticing.
And `n - 1` of the nodes must be written, since every value except the maximum strictly increases.
That is `Ω(n)` reads and `Ω(n)` writes, and this algorithm performs exactly `n` of each. Optimal up
to constant factors, and with a constant factor of 1.

In space it is **not** optimal, and this is the honest caveat. The `O(h)` stack is an artefact of
recursion, not a requirement of the problem: Morris traversal achieves the same `Θ(n)` time with
`O(1)` extra space by temporarily storing the "where do I return to" information inside the tree's
own unused pointers. The recursive version is the right interview answer because it is six lines
and obviously correct; Morris is the right answer to "can you do it in constant space?" and is
worth being able to sketch.

---

# 12. Correctness Reasoning

**The traversal enumerates values in strictly descending order.** By induction on subtree size. A
single node trivially emits one value. For a node `x` with subtrees `L` and `R`: by the induction
hypothesis `R` is emitted in descending order, and every value in `R` is `> x.val` by the BST
property; then `x` is emitted; then `L` is emitted in descending order, and every value in `L` is
`< x.val`. Concatenating a descending sequence of values all above `x.val`, then `x.val`, then a
descending sequence of values all below it, yields a descending sequence. (Uniqueness of the values
makes "descending" strict, but the argument works with duplicates too, giving non-increasing.)

**The accumulator is correct at every node.** Let the descending sequence be `v1 > v2 > … > vn`. By
induction on `k`: before visiting the node holding `v1`, `running_total = 0 = Σ{v : v > v1}` since
`v1` is the maximum. Suppose `running_total = Σ_{i<k} v_i` on arrival at the node holding `v_k`.
The set `{v_1, …, v_{k-1}}` is exactly the set of values greater than `v_k`, because the sequence
is sorted descending and contains every value in the tree. So the assignment
`node.val = running_total + v_k` gives exactly `Σ{v : v >= v_k}`, and the accumulator becomes
`Σ_{i<=k} v_i`, re-establishing the hypothesis for `k + 1`.

**No value is read after it has been overwritten.** The only read of `node.val` is on the line that
adds it to the accumulator, and it is immediately followed by the only write. Since each node is
visited exactly once, its original value is intact at that read and its new value is never read
again by the algorithm.

**The structure is unchanged.** Only `val` fields are assigned; `left` and `right` are never
touched, so the tree shape — and the identity of the root object that gets returned — is preserved.

**It terminates.** Each recursive call descends to a strictly smaller subtree and the null case
returns immediately, so the recursion depth is bounded by the height and the total number of calls
by `2n + 1`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single node | `[5]` → `[5]` | Assuming something greater always exists; adding a phantom 0 term | `running_total` starts at 0, so the only node gets its own value back |
| Empty tree (defensive) | `root = None` | `AttributeError` on `root.val` | The `if node is None: return` guard fires on the first call and `root` is returned as-is |
| Right-skewed chain (max is deepest) | `[1,null,2,null,3,null,4]` → `[10,null,9,null,7,null,4]` | Visiting the node before its right subtree, so the deepest value is added last | The right recursion always completes before the node is touched |
| Left-skewed chain | `[4,3,null,2,null,1]` → `[4,7,null,9,null,10]` | Resetting the accumulator per subtree, so each node only sums its own branch | One `nonlocal` accumulator spans the whole traversal |
| Node with one child only | `[0,null,1]` → `[1,null,1]` | Dereferencing a missing child, or special-casing single-child nodes | The null guard makes a missing child a no-op call |
| A value of `0` in the tree | `[3,0,4]` → `[7,7,4]` | Treating `0` as "nothing to add" and skipping the assignment | `0` is added like any other value; the node still receives the full running total |
| The maximum node | any tree | Expecting every value to change, or forcing the max to include something | It is visited first with `running_total == 0`, so it keeps its own value |
| Deep tree, recursion limit | 10⁴-node skewed chain (LeetCode 538's limits) | `RecursionError` in Python at depth ~1000 | Not an issue at `n <= 100`; use the iterative or Morris version if the limit rises |

---

# 14. Dry Run the Optimal Solution

Example 1's tree — `root = [4,1,6,0,2,5,7,null,null,null,3,null,null,null,8]`:

```text
            4
          /   \
         1     6
        / \   / \
       0   2 5   7
            \     \
             3     8
```

Reverse in-order (right → node → left) from the root visits: the right subtree of 4 first, which
means 7's right child 8, then 7, then 6, then 5; then the root 4; then the left subtree, which
means 2's right child 3, then 2, then 1, then 0.

| step | node visited | original value | `running_total` before | `running_total` after | new value |
| ---- | ------------ | -------------: | ---------------------: | --------------------: | --------: |
| 1 | 8 (rightmost) | 8 | 0 | 8 | **8** |
| 2 | 7 | 7 | 8 | 15 | **15** |
| 3 | 6 | 6 | 15 | 21 | **21** |
| 4 | 5 | 5 | 21 | 26 | **26** |
| 5 | 4 (root) | 4 | 26 | 30 | **30** |
| 6 | 3 | 3 | 30 | 33 | **33** |
| 7 | 2 | 2 | 33 | 35 | **35** |
| 8 | 1 | 1 | 35 | 36 | **36** |
| 9 | 0 (leftmost) | 0 | 36 | 36 | **36** |

Serialised back in level order: `[30,36,21,36,35,26,15,null,null,null,33,null,null,null,8]` — the
expected output.

Two details the trace makes obvious. The visit order is exactly `8,7,6,5,4,3,2,1,0`, i.e. the
sorted values reversed, even though the traversal never compares two values. And the last node —
the minimum, holding `0` — ends up with the whole tree's sum `36`, while adding its own value of
`0` changed nothing; a node holding zero is the one case where the running total does not move.

---

# 15. How I Would Explain This While Coding

> "Every node wants the sum of the values greater than it, plus itself. Those sums are nested — if
> I line the values up from biggest to smallest, each answer is the one before it plus the current
> value. So one accumulator is enough, as long as I can walk the nodes from biggest to smallest.
>
> A BST already stores the values in order. In-order traversal — left, node, right — gives them
> ascending, because everything left of a node is smaller and everything right is bigger. So if I
> flip the two recursive calls and go right, node, left, I get them descending. That's the whole
> trick, and it's a one-line difference from the most standard traversal there is.
>
> I'll keep `running_total` in the enclosing function and declare it `nonlocal` in the helper so
> there's one shared copy — if I initialised it inside the recursion each subtree would be summed
> separately.
>
> At each node: recurse right first, then add the node's value to the total, then write the total
> into the node. That order matters — I have to add before I assign, because the moment I assign I
> lose the original value. Then recurse left.
>
> The helper doesn't need to return anything; the work is the side effect. The outer function
> returns `root`, which is the same object, now mutated. Each node is read once and written once,
> so `O(n)` time, and the only extra space is the recursion stack, `O(h)`."

---

# 16. How I Should Code It in an Interview

1. Declare `running_total = 0` in the **outer** method, then `nonlocal running_total` as the first
   line of the helper. Say why out loud: one accumulator for the entire traversal, not one per
   subtree.
2. Write the null guard first: `if node is None: return`. With this in place you never need to
   check a child before recursing into it, which halves the branching in the body.
3. Write the three body lines in the order `visit(node.right)` / `running_total += node.val` /
   `node.val = running_total`, then `visit(node.left)`. Narrate the first line as "everything
   bigger than me lives here, and it has to be counted before I am".
4. Give the helper a `-> None` return type and do not return anything from it. The result lives in
   the tree.
5. Return `root` from the outer method, not the accumulator and not the helper's result.

Order-of-operations traps to state explicitly:

> **Recurse right before left.** Plain in-order (`left`, node, `right`) visits ascending and
> computes a completely different function — each node would get the sum of everything *less than
> or equal to* it. On a symmetric small test the two can even look similar, so check against a
> tree where the answer is visibly a suffix sum.

> **Add to the total *before* assigning to the node.** Writing `node.val = running_total` first and
> `running_total += node.val` second reads back the value you just wrote, so the accumulator adds
> its own current value to itself. Start with `running_total = 0` and a node of value 5 and you get
> `node.val = 0` and `running_total = 0` — the whole tree collapses to zeros, and it collapses
> silently rather than crashing.

> **Do not initialise the accumulator inside the recursive function.** A local `running_total = 0`
> at the top of `visit` resets it on every call, so each node ends up holding just its own subtree's
> partial sum. This is the same class of bug as forgetting `nonlocal` — in Python, assigning to
> `running_total` without the declaration creates a new local and raises `UnboundLocalError` on the
> `+=`, which at least fails loudly.

> **Do not try to make the recursion return the subtree sum and combine it at the parent.** It is
> the natural instinct for tree problems, and it does not work here: a node's answer depends on
> nodes outside its own subtree (everything greater than it, wherever it lives), so information has
> to flow along the traversal order, not up the tree.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
root = [4,1,6,0,2,5,7,null,null,null,3,null,null,null,8]
Expected: [30,36,21,36,35,26,15,null,null,null,33,null,null,null,8]
The official example, and the strongest single test here: it has both a left- and a right-leaning
branch, an internal node with only a right child, and nine distinct values, so it catches an
ascending traversal (you would get the mirror-image sums) and any per-subtree accumulator reset.
```

```text
root = [0,null,1]
Expected: [1,null,1]
Two nodes, minimum is the root, and one of the values is 0. Catches a missing null-child guard
and any code that assumes a node holding 0 can be skipped.
```

```text
root = [5]
Expected: [5]
Single node. Catches an accumulator that starts at something other than 0, and confirms the
maximum keeps its own value rather than gaining a phantom term.
```

```text
root = [1,null,2,null,3,null,4]   (a right-leaning chain 1 -> 2 -> 3 -> 4)
Expected: [10,null,9,null,7,null,4]
The maximum is the deepest node. Catches visiting the node before its right subtree: with that
bug the root would keep 1 instead of receiving 10.
```

```text
root = [4,3,null,2,null,1]        (a left-leaning chain 4 -> 3 -> 2 -> 1)
Expected: [4,7,null,9,null,10]
The minimum is the deepest node and the accumulator has to survive four levels of descent.
Catches an accumulator declared inside the recursion, which would give [4,3,null,2,null,1].
```

---

# 18. Common Interview Mistakes

- **Traversing in normal in-order** (left, node, right) and accumulating. That solves the mirror
  problem — sum of everything *smaller* — and looks right until you check the numbers.
- **Assigning before adding**, i.e. `node.val = running_total` then `running_total += node.val`.
  Silently zeroes the tree. This is the single most common implementation bug here.
- **Initialising the accumulator inside the recursive helper**, so every subtree starts from zero.
- **Forgetting `nonlocal`** (or using a class attribute inconsistently). In Python this raises
  `UnboundLocalError`, which is at least loud — but candidates often "fix" it by making the helper
  return the total, which then leads to the next mistake.
- **Trying to write it as a bottom-up recursion that returns subtree sums.** A node's new value
  depends on nodes outside its subtree, so no purely bottom-up combination can produce it. The
  information flows in traversal order, not up the tree.
- **Collecting all values and sorting** — correct, `O(n log n)`, and it wastes the BST. Fine as a
  stated stepping stone; a bad final answer.
- **Reading `node.val` again after overwriting it**, e.g. computing the children's contribution
  from the parent's already-updated value.
- **Returning the helper's result or the accumulator** instead of `root`. The signature returns the
  tree.
- **Claiming `O(1)` space for the recursive version.** The call stack is `O(h)`, which is `O(n)` on
  a skewed tree. If you want to claim `O(1)`, you have to write Morris.

---

# 19. Pattern Recognition

## Main Pattern

**Reverse in-order traversal of a BST with a running accumulator** — more generally, "walk a sorted
structure in the direction that makes each answer a prefix of the walk".

## What clues should make me think of it?

- The input is a **BST**, and the quantity being asked for depends on the *ordering* of values
  rather than on the tree's shape. That combination almost always means an in-order walk, in one
  direction or the other.
- The per-node answer is defined over **all values above (or below) a threshold** — a suffix or
  prefix sum, a rank, a count of greater elements. Suffix means walk descending; prefix means walk
  ascending.
- The `n` answers are **nested**: each differs from the next by a single term. That is the
  signature of "one accumulator, one pass" and it applies well beyond trees.
- The problem says **in place** and returns the same root, which rules out approaches that
  reconstruct a new structure.

## When should I NOT use this pattern?

- When the tree is **not a search tree**. Without the ordering, the traversal order tells you
  nothing about value order, and you genuinely need to collect and sort — `O(n log n)`.
- When the tree is **live** and values are inserted or deleted between queries. Rewriting every
  node per update is `Θ(n)`; the right structure is a BST augmented with subtree sums, giving
  `O(h)` per update and per query.
- When the per-node answer depends on the node's **subtree** rather than on the value ordering
  (subtree size, subtree sum, height, diameter). Those are bottom-up post-order recursions where
  the child calls return values to the parent.
- When you need **`O(1)` space** and cannot use recursion — then it is Morris, which is the same
  idea with different plumbing.

## Related pattern

*Kth Smallest Element in a BST* is the closest sibling: same in-order walk, but the accumulator is
a counter and the traversal stops early. *Validate Binary Search Tree* uses the same "in-order is
sorted" fact as a *test* rather than as a tool. *Binary Tree Maximum Path Sum* (problem 116) is the
useful contrast — there the recursion genuinely returns a value up to the parent, because the
answer at a node is about its subtree; here it returns nothing, because the answer at a node is
about the traversal order. Recognising which of those two shapes a tree problem has is most of the
work in tree questions.

---

# 20. Interview Follow-Ups

**"What if the BST allowed duplicate values?"**
You have to decide whether two equal nodes count each other. Under the natural reading — each node
gets the sum of values strictly greater than it, plus itself — equal nodes must all receive the same
answer, so the accumulator has to be applied to a whole group of equal values at once: read the run
of equal values, add them all, then assign the same total to each. The single-accumulator version as
written would give the second duplicate a larger value than the first.

**"Can you do it without recursion?"**
Yes, with an explicit stack: push nodes while walking right as far as possible, then pop, update
the accumulator and the node, and switch to the popped node's left child. It is the standard
iterative in-order loop with `left` and `right` exchanged, and it moves the `O(h)` cost from the
call stack to an explicit list — same space, but immune to Python's recursion limit, which matters
at LeetCode 538's `10^4`-node scale.

**"Can you do it in `O(1)` extra space?"**
Morris traversal — section 21.

**"Is the result still a BST?"**
No. Reading the new values in order of the original keys gives a non-increasing sequence, so the
BST invariant is inverted wherever values differ. If you needed the result to remain searchable you
would have to rebuild it, or store the greater-sum in a separate field and leave `val` alone.

**"What if I need the *smaller* sum tree instead?"**
Swap the two recursive calls back to normal in-order — left, node, right. Everything else is
identical. That symmetry is a good sign that you understood the mechanism rather than memorising a
shape.

**"What if the tree is huge and this query is repeated after updates?"**
Augment each node with the sum of its subtree, maintained on insert and delete. Then "sum of all
keys greater than `x`" is answered by a single root-to-`x` descent that accumulates the right-hand
subtree sums it passes, in `O(h)`. That is the real-world version of this problem, and it is what
an order-statistics tree or a Fenwick tree over the key space is for.

**"What if values could be negative?"**
The algorithm is unchanged — nothing in it depends on the sign. The only casualty is the incidental
observation that the new values are non-increasing in the original key, which relies on the terms
being non-negative.

---

# 21. Alternative Optimal Approach

**Morris traversal — the same descending walk in `O(1)` extra space.**

Recursion (or an explicit stack) exists only to remember where to return to after finishing a
subtree. Morris traversal stores that information inside the tree itself, in pointers that are
currently `None`, and removes it again on the way back — so the tree is left exactly as it was
structurally, with no auxiliary storage at all.

For the reverse in-order order we need, the roles are mirrored from the textbook version: before
descending into a node's **right** subtree, we find that subtree's **leftmost** node — the node
that will be visited immediately before returning to us — and point its `left` pointer back at us
as a thread. When the walk later arrives at that node with its `left` already pointing at us, we
know the right subtree is finished, so we undo the thread, process the node, and move left.

```python
from typing import Optional


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right


class Solution:
    def bstToGst(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        running_total = 0
        node = root

        while node is not None:
            if node.right is None:
                running_total += node.val
                node.val = running_total
                node = node.left
            else:
                # Leftmost node of the right subtree: the node visited immediately
                # before `node` in the reverse in-order order.
                predecessor = node.right
                while predecessor.left is not None and predecessor.left is not node:
                    predecessor = predecessor.left

                if predecessor.left is None:
                    predecessor.left = node       # thread back to node, then descend
                    node = node.right
                else:
                    predecessor.left = None       # thread already used: undo it
                    running_total += node.val
                    node.val = running_total
                    node = node.left

        return root
```

The `predecessor.left is not node` test in the inner `while` is what stops the search walking round
a thread we placed earlier — without it the loop never terminates. And restoring `predecessor.left`
to `None` is not optional bookkeeping: skip it and the caller is handed a structurally corrupted
tree with cycles in it.

- **Time:** still `Θ(n)`. Each edge is traversed a constant number of times — the inner
  predecessor search can walk a path more than once, but each edge participates in at most two such
  walks (once to place a thread, once to find it), so the total remains linear. The constant factor
  is roughly double the recursive version's.
- **Space:** `O(1)` — one accumulator and two node pointers, regardless of the tree's height.

When to prefer which: the recursive version is what you write in an interview, because it is six
lines, obviously correct, and easy to narrate. Morris is the answer to "can you do it in constant
space?", and it is worth being able to explain the threading idea even if you would not write it
from memory under time pressure. It also has a real drawback beyond complexity: it **mutates the
tree during the traversal**, so it is unsafe if anything else can observe the tree concurrently, and
it cannot be used on a tree you are not allowed to modify.

The middle option — an explicit stack running the same right/node/left order — gets you immunity
from Python's recursion limit at `O(h)` space and no pointer surgery. That is usually the right
production choice.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Reverse in-order traversal (right → node → left) with one running accumulator
**Brute Force:** Collect all values, then for each node sum the values `>=` its original value
**Brute Time:** `Θ(n²)` — `n` full scans of the value list
**Bottleneck:** The `n` sums are nested (each is the previous plus one term) but are recomputed
from scratch; the BST's ordering is never used
**Key Insight:** In-order on a BST is ascending, so right → node → left is **descending** — and in
descending order "everything greater than me" is exactly "everything I have already visited"
**Optimal Algorithm:** `visit(right)`; `running_total += node.val`; `node.val = running_total`;
`visit(left)`
**Optimal Time:** `Θ(n)` — every node read once and written once
**Optimal Space:** `O(h)` recursion stack (`O(log n)` balanced, `O(n)` skewed); `O(1)` with Morris
**Invariant:** On arrival at a node, `running_total` is the sum of all original values strictly
greater than that node's original value
**Main Edge Case:** The maximum node — visited first with the total at 0, so it keeps its own value
**Main Coding Trap:** Add to the accumulator **before** overwriting `node.val`; reversing those two
lines reads back the value just written and zeroes the whole tree

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python files,
no notebooks. Searching by problem title, by the LeetCode slug
`binary-search-tree-to-greater-sum-tree`, by the equivalent problem's slug
`convert-bst-to-greater-tree`, and by the normalised filename
`157_binary_search_tree_to_greater_sum_tree` returned nothing.

If an implementation turns up later, the four checks are: (a) does it recurse **right** before
left, so the walk is descending; (b) does it add to the accumulator before assigning to `node.val`
rather than after; (c) is the accumulator shared across the whole traversal rather than
re-initialised per call; and (d) does it return `root` rather than the accumulator or the helper's
result.
