# 1038. Binary Search Tree to Greater Sum Tree: model 7-step loop

[LeetCode 1038](https://leetcode.com/problems/binary-search-tree-to-greater-sum-tree/) · Day 19, mixed (unlabelled practice) · Best tool: reverse in-order traversal, taught on Day 17.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 100 nodes; distinct values from 0 to 100 [Likely].
- Summing larger values separately for each node is O(n^2) = 10^4: it passes, but one O(n) traversal exists [Certain].

**Common wrong turn here:** traversing in normal in-order, which visits small values first.

## 2. Contract
- **Input:** the root of a BST.
- **Output:** the same tree with each value replaced by the sum of all original values greater than or equal to it [Certain].
- **Edge cases the output must handle:**
  - one node;
  - a node with value 0;
  - a skewed tree.

**Common wrong turn here:** using already-updated values when summing, which double counts.

## 3. Brute force
Collect all values; for each node, set its value to the sum of collected values `≥` its original value. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** updating nodes while still collecting values.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting the values first, which the BST already provides.

## 5. Redundancy
> The brute force re-adds the larger values for every node, though visiting nodes from largest to smallest (right, node, left) lets one running total supply each node's answer.

**Common wrong turn here:** "sums repeat" without the descending traversal order.

## 6. Tool and invariant
> Reverse in-order traversal with a running total: when a node is visited, the total equals the sum of all values greater than it; add its value and write the total into the node.

**Common wrong turn here:** writing the total before adding the node's own value.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `total = 0`.
2. Visit right subtree, then the node (`total += val`, `val = total`), then the left subtree.
3. Return the root.

| Input | Expected | What it catches |
|---|---|---|
| `root = [4, 1, 6, 0, 2, 5, 7, None, None, None, 3, None, None, None, 8]` | `[30, 36, 21, 36, 35, 26, 15, None, None, None, 33, None, None, None, 8]` | the ordinary case |
| `root = [0, None, 1]` | `[1, None, 1]` | a zero value |
| `root = [1]` | `[1]` | one node |
| `root = [2, 1, 3]` | `[5, 6, 3]` | three nodes |
| `root = [3, 2, None, 1]` | `[3, 5, None, 6]` | a left path |

**Common wrong turn here:** testing only one node.

## If you got stuck
- **At step 3:** a comprehension gap. List the values in descending order and write the running sums.
- **At step 5:** the real algorithmic difficulty here is small: reverse in-order visits values in descending order.
- **At step 7:** an implementation problem. Add first, then write.
