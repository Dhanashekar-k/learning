# Correct BST with two nodes swapped: model 7-step loop

[Recover Binary Search Tree (LeetCode 99, Striver A2Z item)](https://leetcode.com/problems/recover-binary-search-tree/) · Day 17, optional · Tools allowed: Days 1 to 17 (binary search trees, Day 17)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 to 1000 nodes; exactly two nodes' values are swapped [Likely].
- One inorder pass finds both, O(n) [Certain].

**Common wrong turn here:** assuming the swapped nodes are adjacent in inorder (they may be far apart).

## 2. Contract
- **Input:** `root`, modified in place.
- **Output:** nothing; the two values are swapped back [Certain].
- **Edge cases the output must handle:**
  - swapped nodes adjacent in inorder;
  - swapped nodes far apart;
  - the root involved.

**Common wrong turn here:** rebuilding the tree (only values may change).

## 3. Brute force
Collect inorder values, sort them, and write them back in inorder. Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** writing back in preorder.

## 4. Target complexity
O(n) time, O(h) space; O(1) with Morris [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Sorting all values ignores that swapping two values creates at most two inversions in the inorder sequence, and the swapped nodes are the first element of the first inversion and the second element of the last.

**Common wrong turn here:** not naming the two inversions.

## 6. Tool and invariant
> During inorder, track prev; at each prev.val > cur.val: if first is unset, first = prev; always second = cur. Swap first and second values at the end.

**Common wrong turn here:** setting second only at the first inversion, which fails when the nodes are far apart.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Iterative inorder with prev.
2. Record first and second at inversions.
3. Swap their values.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 3, None, None, 2]` | `[3, 1, None, None, 2]` | adjacent in inorder |
| `root = [3, 1, 4, None, None, 2]` | `[2, 1, 4, None, None, 3]` | far apart |
| `root = [2, 3, 1]` | `[2, 1, 3]` | children swapped |
| `root = [1, 2]` | `[2, 1]` | two nodes |

**Common wrong turn here:** no far-apart test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the inorder of the second tree.
- **At step 5:** the real algorithmic difficulty. How many inversions does one swap create?
- **At step 7:** an implementation problem. Overwrite second at every inversion.
