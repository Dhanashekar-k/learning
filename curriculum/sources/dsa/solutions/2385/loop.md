# 2385. Amount of Time for Binary Tree to Be Infected: model 7-step loop

[LeetCode 2385](https://leetcode.com/problems/amount-of-time-for-binary-tree-to-be-infected/) · Day 27, online-assessment style · Best tool: turn the tree into an undirected graph and BFS (Days 17 and 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 nodes with unique values; `start` is one of them [Likely].
- One traversal to build parent links plus one BFS: O(n). A path-shaped tree is 10^5 deep, so recursion is risky [Certain].

**Common wrong turn here:** BFS that follows only child pointers, which cannot spread upward.

## 2. Contract
- **Input:** `root` and the value `start`.
- **Output:** the number of minutes until every node is infected, where each minute the infection spreads from infected nodes to their parent and children [Certain].
- **Edge cases the output must handle:**
  - a single node (0);
  - start at the root;
  - start at a deep leaf, so the farthest node is on another branch.

**Common wrong turn here:** returning the height of the subtree under start.

## 3. Brute force
Record parents and depths; for every node, compute its distance to start by walking both up to their lowest common ancestor; the answer is the largest distance. Time O(n·h), space O(n) [Certain].

**Common wrong turn here:** measuring only downward distances.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** recomputing LCAs per node.

## 5. Redundancy
> The brute force walks up to an ancestor separately for every node, though once each node knows its parent the tree is an undirected graph, and one BFS from start gives every node's distance at once.

**Common wrong turn here:** "walks repeat" without treating the tree as a graph.

## 6. Tool and invariant
> Build parent pointers with an iterative traversal, then BFS from the start node over left, right and parent; each BFS level is one minute, and the number of levels after the first is the answer.

**Common wrong turn here:** counting the starting level as a minute.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Traverse to record each node's parent and find the start node.
2. BFS from start over the three neighbours, with a visited set.
3. Return the number of BFS levels minus one.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 5, 3, None, 4, 10, 6, 9, 2], start = 3` | `4` | spread up and across |
| `root = [1], start = 1` | `0` | one node |
| `root = [1, 2, None, 3, None, 4], start = 4` | `3` | start at the bottom of a path |
| `root = [1, 2, 3], start = 2` | `2` | across the root |
| `root = [1, 2, 3, 4, 5], start = 1` | `2` | start at the root |

**Common wrong turn here:** no test where start is a leaf.

## If you got stuck
- **At step 3:** a comprehension gap. Simulate the first test minute by minute.
- **At step 5:** the real algorithmic difficulty. Add parent links; then it is plain BFS.
- **At step 7:** an implementation problem. Three neighbours per node; minutes = levels − 1.
