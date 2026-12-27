# Vertical Order Traversal: model 7-step loop

[Vertical Order Traversal of a Binary Tree (LeetCode 987, Striver A2Z item)](https://leetcode.com/problems/vertical-order-traversal-of-a-binary-tree/) · Day 17, optional · Tools allowed: Days 1 to 17 (breadth-first search and binary search trees, Day 17)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 1000 nodes; values 0 to 1000 [Likely].
- Collecting (column, row, value) and sorting is O(n log n) [Certain].

**Common wrong turn here:** breaking ties within a column by insertion order (ties at the same row and column are sorted by value).

## 2. Contract
- **Input:** `root`.
- **Output:** columns from left to right; within a column, nodes by row, and by value when row and column tie [Certain].
- **Edge cases the output must handle:**
  - two nodes at the same position;
  - one node;
  - a skewed tree.

**Common wrong turn here:** ordering within a column by BFS order only.

## 3. Brute force
Collect all (col, row, val) triples, then for each column from min to max scan all triples for that column and sort them. Time O(n · W + n log n), space O(n) [Certain].

**Common wrong turn here:** forgetting the value tiebreak.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** nothing faster in general.

## 5. Redundancy
> Scanning all triples once per column repeats the scan W times, though one sort by (column, row, value) groups the columns in order.

**Common wrong turn here:** not naming the composite sort key.

## 6. Tool and invariant
> Root at (0, 0); left child (col − 1, row + 1), right child (col + 1, row + 1); sort all triples by (col, row, val) and split by column.

**Common wrong turn here:** sorting by (row, col, val).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. DFS assigning coordinates.
2. Sort the triples.
3. Group consecutive equal columns.

| Input | Expected | What it catches |
|---|---|---|
| `root = [3, 9, 20, None, None, 15, 7]` | `[[9], [3, 15], [20], [7]]` | the ordinary case |
| `root = [1, 2, 3, 4, 5, 6, 7]` | `[[4], [2], [1, 5, 6], [3], [7]]` | tie at the same position |
| `root = [1]` | `[[1]]` | one node |
| `root = [1, 2, 3, 4, 6, 5, 7]` | `[[4], [2], [1, 5, 6], [3], [7]]` | tie broken by value |

**Common wrong turn here:** no same-position tie test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the coordinates of every node in the second tree.
- **At step 5:** the real algorithmic difficulty. What single key orders everything?
- **At step 7:** an implementation problem. Sort by (col, row, val).
