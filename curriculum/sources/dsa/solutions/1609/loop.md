# 1609. Even Odd Tree: model 7-step loop

[LeetCode 1609](https://leetcode.com/problems/even-odd-tree/) · Day 44 (tree review) · Tools allowed: Days 1 to 44 (BFS by levels, Day 17).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 10^5 nodes; values 1 to 10^6 [Likely].
- One BFS is O(n) [Certain].

**Common wrong turn here:** checking only the parity, not the strict ordering.

## 2. Contract
- **Input:** `root`.
- **Output:** `True` if at every even depth (root depth 0) values are odd and strictly increasing left to right, and at every odd depth values are even and strictly decreasing [Certain].
- **Edge cases the output must handle:**
  - a single node (even value fails);
  - equal neighbours on a level (fails);
  - levels with one node.

**Common wrong turn here:** allowing equal values ("strictly").

## 3. Brute force
Collect each level's values with a pre-order DFS that appends to a list per depth (left before right), then check every level. Time O(n), space O(n) [Certain].

**Common wrong turn here:** visiting right before left, which reverses the order.

## 4. Target complexity
O(n) time, O(width) space [Certain].

**Common wrong turn here:** none; the point is the level-order bookkeeping.

## 5. Redundancy
> Storing whole levels is unnecessary, though a level-order traversal compares each node only with the previous node on the same level, so one value per level suffices.

**Common wrong turn here:** keeping whole levels in memory when one previous value per level is enough.

## 6. Tool and invariant
> BFS level by level with `prev` reset per level (−inf on even levels, +inf on odd); each value must have the right parity and be strictly greater (even level) or strictly smaller (odd level) than prev.

**Common wrong turn here:** forgetting to reset prev at each level.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Queue with the root; level = 0.
2. For each level, scan left to right checking parity and order against prev.
3. Return True if no check fails.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 10, 4, 3, None, 7, 9, 12, 8, 6, None, None, 2]` | `True` | the ordinary case |
| `root = [5, 4, 2, 3, 3, 7]` | `False` | equal values on a level |
| `root = [5, 9, 1, 3, 5, 7]` | `False` | odd values on an odd level |
| `root = [1]` | `True` | single odd node |
| `root = [2]` | `False` | single even node |
| `root = [11, 8, 6, 1, 3, 9, 11, 30, 20, 18, 16, 12, 10, 4, 2, 17]` | `True` | four full levels |

**Common wrong turn here:** no equal-values test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the levels of the second test.
- **At step 5:** the real algorithmic difficulty here is small: compare with the previous node on the level.
- **At step 7:** an implementation problem. Reset prev per level; strict comparisons.
