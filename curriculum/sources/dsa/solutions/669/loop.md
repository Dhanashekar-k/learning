# 669. Trim a Binary Search Tree: model 7-step loop

[LeetCode 669](https://leetcode.com/problems/trim-a-binary-search-tree/) · Test 3, cold · Best tool: recursion on BST ordering, taught on Day 17.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 nodes; distinct values from 0 to 10^4; `low ≤ high` [Likely].
- Rebuilding from scratch is O(n·h); trimming in place visits each kept node once: O(n) [Certain].

**Common wrong turn here:** deleting nodes one by one with general BST deletion.

## 2. Contract
- **Input:** `root`, `low`, `high`.
- **Output:** the root of the tree after removing every node outside `[low, high]`, keeping the relative structure of the remaining nodes (a kept node's descendants stay its descendants); the root may change or disappear [Certain].
- **Edge cases the output must handle:**
  - the root itself is removed;
  - everything is removed;
  - nothing is removed.

**Common wrong turn here:** returning the original root when it was trimmed away.

## 3. Brute force
Take the preorder sequence, drop values outside the range, and insert the rest into an empty BST in that order (a BST with distinct values is rebuilt exactly by inserting its preorder). Time O(n·h), space O(n) [Certain].

**Common wrong turn here:** inserting the kept values in sorted order, which builds a path instead of the original shape.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** visiting subtrees that the ordering already proves are entirely out of range.

## 5. Redundancy
> The rebuild re-inserts every kept value from the root, though the ordering says that if a node is below `low`, its whole left subtree is too and only its trimmed right subtree survives in its place (symmetrically above `high`).

**Common wrong turn here:** "rebuilding is slow" without the which-side-survives rule.

## 6. Tool and invariant
> `trim(node)`: if `node.val < low` return `trim(node.right)`; if `node.val > high` return `trim(node.left)`; otherwise keep the node and set `left = trim(left)`, `right = trim(right)`.

**Common wrong turn here:** returning None as soon as a node is out of range, which drops in-range nodes below it.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If node is None, return None.
2. Out of range below: recurse right; above: recurse left.
3. In range: trim both children in place and return the node.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 0, 2], low = 1, high = 2` | `[1, None, 2]` | a left leaf removed |
| `root = [3, 0, 4, None, 2, None, None, 1], low = 1, high = 3` | `[3, 2, None, 1]` | a removed node replaced by its right subtree |
| `root = [1], low = 1, high = 1` | `[1]` | nothing removed |
| `root = [1, None, 2], low = 2, high = 4` | `[2]` | the root removed |
| `root = [2, 1, 3], low = 4, high = 5` | `[]` | everything removed |

**Common wrong turn here:** no test where the root changes.

## If you got stuck
- **At step 3:** a comprehension gap. In the second test, cross out 0 and 4 and redraw.
- **At step 5:** the real algorithmic difficulty. An out-of-range node is replaced by its trimmed subtree on the in-range side.
- **At step 7:** an implementation problem. Recurse into the surviving side instead of returning None.
