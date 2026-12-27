# 1161. Maximum Level Sum of a Binary Tree: model 7-step loop

[LeetCode 1161](https://leetcode.com/problems/maximum-level-sum-of-a-binary-tree/) · Day 1 cold set (baseline, unlabelled) · Best tool: breadth-first search by levels, taught on Day 17 (depth-first search with a depth counter, Day 16, also works).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Between 1 and 10^4 nodes; values in [-10^5, 10^5] [Likely].
- A tree of 10^4 nodes can be a single path 10^4 deep, so recursion depth matters in Python; level sums can be negative [Certain].

**Common wrong turn here:** assuming values are non-negative and starting the best sum at 0.

## 2. Contract
- **Input:** the root of a binary tree.
- **Output:** the level number (root is level 1) whose node values have the largest sum; on a tie, the smallest such level [Certain].
- **Edge cases the output must handle:**
  - a single node: level 1;
  - all values negative: the best sum is negative;
  - a tie between levels: return the shallower one;
  - a path-shaped tree 10^4 deep.

**Common wrong turn here:** returning the sum instead of the level, or numbering levels from 0.

## 3. Brute force
Find the height h; for each level L from 1 to h, traverse the whole tree and add the values at depth L. Time O(n·h), which is O(n^2) on a path; space O(h) [Certain].

**Common wrong turn here:** using a recursive traversal on a path of 10^4 nodes without thinking about Python's recursion limit.

## 4. Target complexity
O(n): visit every node once [Certain].

**Common wrong turn here:** storing every level as a separate list "to sum later"; it is still O(n) but doubles the memory for nothing.

## 5. Redundancy
> The brute force traverses the whole tree once per level, though a single traversal can add every node's value to its own level's total.

**Common wrong turn here:** naming the waste as "visiting nodes twice"; it is visiting every node h times.

## 6. Tool and invariant
> Breadth-first search by rounds: at the start of each round the queue holds exactly the nodes of the current level, so summing the queue's contents gives that level's total before the children are enqueued.

**Common wrong turn here:** popping and appending in one undivided loop without recording how many nodes belong to the current level, which mixes two levels in one sum.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Queue = [root], `level = 0`, `best_sum = -infinity`, `best_level = 1`.
2. While the queue is not empty: `level += 1`; take its current size `k`; pop `k` nodes, add their values, enqueue their children.
3. If the round's sum is strictly greater than `best_sum`, record it and `level` (strict, so ties keep the earlier level).
4. Return `best_level`.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 7, 0, 7, -8, None, None]` | `2` | the ordinary case (sums 1, 7, -1) |
| `root = [989, None, 10250, 98693, -89388, None, None, None, -32127]` | `2` | lopsided shape and large values |
| `root = [-5, -1, -1]` | `2` | all negative; starting at 0 would fail |
| `root = [3, 1, 2]` | `1` | a tie keeps the smaller level |
| `root = [-1]` | `1` | a single node |

**Common wrong turn here:** using `>=` when updating the best, which returns the deeper level on a tie.

## If you got stuck
- **At step 3:** a comprehension gap. Write the level sums of the first example by hand; the problem is "argmax over those sums".
- **At step 5:** the real algorithmic difficulty. Ask what you need per node: only its depth. Any traversal that knows the depth, or that processes one level per round, does the job in one pass.
- **At step 7:** an implementation problem. Usually mixing levels in the queue (fix: freeze the queue size at the start of a round) or the tie rule (`>` not `>=`).
