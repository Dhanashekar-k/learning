# 98. Validate Binary Search Tree: model 7-step loop

[LeetCode 98](https://leetcode.com/problems/validate-binary-search-tree/) · Day 17, core · Tools allowed: Days 1 to 17 (BST properties and in-order traversal, Day 17).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 nodes; values span the full 32-bit range [Likely].
- Comparing each node with its whole subtrees is O(n·h): slow on skewed trees. O(n) is the target. Sentinels like ±2^31 collide with real values; use ±infinity or None [Certain].

**Common wrong turn here:** using `INT_MIN`/`INT_MAX` as bounds, which fails when a node holds exactly that value.

## 2. Contract
- **Input:** the root of a non-empty tree.
- **Output:** `True` if every node's left subtree holds only smaller values and its right subtree only larger values (strictly; duplicates are invalid) [Certain].
- **Edge cases the output must handle:**
  - a violation deep in a subtree that each parent-child pair hides;
  - equal values;
  - extreme 32-bit values.

**Common wrong turn here:** checking only `left.val < node.val < right.val` for each node.

## 3. Brute force
For every node, scan its whole left subtree for a value `≥` it and its right subtree for a value `≤` it. Time O(n·h), O(n^2) on a path; space O(h) [Certain].

**Common wrong turn here:** scanning only immediate children.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** collecting the in-order list and then sorting it to compare (O(n log n)).

## 5. Redundancy
> The brute force rescans subtrees for every ancestor, though everything an ancestor requires of a node collapses into one open interval `(low, high)` that narrows by one bound per step down.

**Common wrong turn here:** "subtrees are rescanned" without the interval.

## 6. Tool and invariant
> DFS carrying `(low, high)`: a node is valid if `low < val < high`; its left child gets `(low, val)` and its right child `(val, high)`; equivalently, an in-order traversal must be strictly increasing.

**Common wrong turn here:** passing `(low, high)` unchanged to one side.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Stack of `(node, −inf, +inf)` starting at the root.
2. Pop; if `not low < val < high`, return False.
3. Push `(left, low, val)` and `(right, val, high)`; return True at the end.

| Input | Expected | What it catches |
|---|---|---|
| `root = [2, 1, 3]` | `True` | a valid tree |
| `root = [5, 1, 4, None, None, 3, 6]` | `False` | a child smaller than its parent |
| `root = [5, 4, 6, None, None, 3, 7]` | `False` | a deep violation every parent-child check misses |
| `root = [1, 1]` | `False` | a duplicate |
| `root = [2147483647]` | `True` | the maximum value |
| `root = [-2147483648, None, 2147483647]` | `True` | both extremes |

**Common wrong turn here:** no test where all parent-child pairs look fine.

## If you got stuck
- **At step 3:** a comprehension gap. In the third test, find which ancestor 3 violates.
- **At step 5:** the real algorithmic difficulty. Every ancestor contributes one bound; carry the tightest two.
- **At step 7:** an implementation problem. Strict comparisons and infinite initial bounds.
