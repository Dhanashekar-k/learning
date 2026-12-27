# Top View of BT: model 7-step loop

[Top View of Binary Tree (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/top-view-of-binary-tree/1) · Day 17, optional · Tools allowed: Days 1 to 17 (breadth-first search and binary search trees, Day 17)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: for each column from left to right, the first node reached by a left-to-right level-order traversal; signature `topView(self, root)` [Unclear].

## 1. Constraints
- 1 to 10^5 nodes [Unclear].
- One BFS with a column map, O(n) [Certain].

**Common wrong turn here:** a DFS that records the first node seen per column (DFS order is not level order).

## 2. Contract
- **Input:** `root`.
- **Output:** the top view, columns left to right [Certain].
- **Edge cases the output must handle:**
  - one node;
  - a node hidden behind a higher one;
  - a deep left branch that sticks out.

**Common wrong turn here:** taking the deepest node per column (that is the bottom view).

## 3. Brute force
Collect (col, row, BFS index, val) for every node and, per column, take the smallest (row, BFS index). Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** breaking ties by value.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting per column.

## 5. Redundancy
> Sorting all candidates per column is unnecessary, because BFS already visits nodes in (row, left-to-right) order, so the first node seen in each column is the answer.

**Common wrong turn here:** not linking BFS order to the tie rule.

## 6. Tool and invariant
> BFS with (node, col); record a column only the first time it appears; track min and max column.

**Common wrong turn here:** overwriting the column entry on later visits.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. BFS from (root, 0).
2. first.setdefault(col, val).
3. Output first[c] for c from min to max.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 3]` | `[2, 1, 3]` | the ordinary case |
| `root = [10, 20, 30, 40, 60, 90, 100]` | `[40, 20, 10, 30, 100]` | hidden nodes |
| `root = [1]` | `[1]` | one node |
| `root = [1, 2, None, 3, None, 4]` | `[4, 3, 2, 1]` | left spine |

**Common wrong turn here:** no hidden-node test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the columns for the second tree.
- **At step 5:** the real algorithmic difficulty. Why does BFS order match the 'top' rule?
- **At step 7:** an implementation problem. Record only the first visit per column.
