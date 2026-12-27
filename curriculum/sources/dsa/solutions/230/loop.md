# 230. Kth Smallest Element in a BST: model 7-step loop

[LeetCode 230](https://leetcode.com/problems/kth-smallest-element-in-a-bst/) · Day 17, core · Tools allowed: Days 1 to 17 (in-order traversal of a BST, Day 17).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 nodes; `1 ≤ k ≤ n` [Likely].
- Sorting all values is O(n log n) and passes; the BST order allows O(h + k) [Certain].

**Common wrong turn here:** ignoring the BST property and sorting.

## 2. Contract
- **Input:** the root of a BST and k (1-indexed).
- **Output:** the k-th smallest value [Certain].
- **Edge cases the output must handle:**
  - k = 1 (the leftmost node);
  - k = n (the rightmost node);
  - a skewed tree.

**Common wrong turn here:** treating k as 0-indexed.

## 3. Brute force
Collect all values, sort, return index k − 1. Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** collecting in preorder and assuming it is sorted.

## 4. Target complexity
O(h + k) time, O(h) space [Certain].

**Common wrong turn here:** a full in-order traversal into a list when you could stop at k.

## 5. Redundancy
> Sorting re-derives an order the tree already stores, since an in-order walk of a BST visits values in increasing order, and it can stop after the k-th visit.

**Common wrong turn here:** "sorting is slow" without the in-order fact.

## 6. Tool and invariant
> Iterative in-order traversal with a stack: push the left spine, pop a node (the next smallest), count it, and move to its right child; the k-th pop is the answer.

**Common wrong turn here:** counting nodes when pushed instead of when popped.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `stack = []`, `node = root`.
2. Loop: push left spine; `node = stack.pop()`; `k −= 1`; if `k == 0`, return `node.val`.
3. `node = node.right`.

| Input | Expected | What it catches |
|---|---|---|
| `root = [3, 1, 4, None, 2], k = 1` | `1` | the smallest |
| `root = [5, 3, 6, 2, 4, None, None, 1], k = 3` | `3` | in the middle |
| `root = [1], k = 1` | `1` | one node |
| `root = [2, 1, 3], k = 3` | `3` | the largest |
| `root = [3, 1, 4, None, 2], k = 4` | `4` | after a right child in a left subtree |

**Common wrong turn here:** no test with k = n.

## If you got stuck
- **At step 3:** a comprehension gap. Write the in-order sequence of the second test.
- **At step 5:** the real algorithmic difficulty here is small: in-order equals sorted order for a BST.
- **At step 7:** an implementation problem. Count at pop time and stop early.
