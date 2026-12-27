# 103. Binary Tree Zigzag Level Order Traversal: model 7-step loop

[LeetCode 103](https://leetcode.com/problems/binary-tree-zigzag-level-order-traversal/) · Day 17, optional · Tools allowed: Days 1 to 17 (breadth-first search and binary search trees, Day 17)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 to 2000 nodes [Likely].
- One BFS, O(n) [Certain].

**Common wrong turn here:** reversing the order in which children are pushed, which scrambles later levels.

## 2. Contract
- **Input:** `root`.
- **Output:** level values left to right, then right to left, alternating [Certain].
- **Edge cases the output must handle:**
  - empty tree;
  - one node;
  - uneven levels.

**Common wrong turn here:** starting right to left.

## 3. Brute force
DFS collecting each depth's values left to right, then reverse every odd depth. Time O(n), space O(n) [Certain].

**Common wrong turn here:** reversing even depths.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Collecting levels and reversing afterwards makes a second pass, though a BFS can write each level in the right direction as it goes.

**Common wrong turn here:** no big-O gain; it is a cleaner single pass.

## 6. Tool and invariant
> BFS processes level d from the queue left to right; store it reversed when d is odd; children are always enqueued left then right.

**Common wrong turn here:** alternating the child order instead of the output order.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Queue with the root.
2. For each level, collect values; reverse on odd levels.
3. Append to the result.

| Input | Expected | What it catches |
|---|---|---|
| `root = [3, 9, 20, None, None, 15, 7]` | `[[3], [20, 9], [15, 7]]` | the ordinary case |
| `root = [1]` | `[[1]]` | one node |
| `root = []` | `[]` | empty |
| `root = [1, 2, 3, 4, None, None, 5]` | `[[1], [3, 2], [4, 5]]` | uneven |

**Common wrong turn here:** no empty-tree test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the levels of the first tree.
- **At step 5:** the real algorithmic difficulty. What changes between levels: the output order or the visiting order?
- **At step 7:** an implementation problem. Keep enqueuing left then right.
