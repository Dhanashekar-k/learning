# Bottom view of BT: model 7-step loop

[Bottom View of Binary Tree (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/bottom-view-of-binary-tree/1) · Day 17, optional · Tools allowed: Days 1 to 17 (breadth-first search and binary search trees, Day 17)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: for each column, the last node reached by a left-to-right level-order traversal (so on a tie at the deepest row, the later one wins); signature `bottomView(self, root)` [Unclear].

## 1. Constraints
- 1 to 10^5 nodes [Unclear].
- One BFS with a column map, O(n) [Certain].

**Common wrong turn here:** taking the first node per column (that is the top view).

## 2. Contract
- **Input:** `root`.
- **Output:** the bottom view, columns left to right [Certain].
- **Edge cases the output must handle:**
  - one node;
  - two deepest nodes in one column (the later one wins);
  - a skewed tree.

**Common wrong turn here:** breaking ties by the earlier node.

## 3. Brute force
Collect (col, row, BFS index, val) and, per column, take the largest (row, BFS index). Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** ignoring the BFS index on ties.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting per column.

## 5. Redundancy
> Comparing candidates per column is unnecessary, because overwriting a column's entry during BFS leaves exactly the last node in (row, left-to-right) order.

**Common wrong turn here:** not linking overwrite order to the tie rule.

## 6. Tool and invariant
> BFS with (node, col); always overwrite last[col]; track min and max column.

**Common wrong turn here:** writing only when the column is new.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. BFS from (root, 0).
2. last[col] = val every time.
3. Output last[c] for c from min to max.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 3, 2]` | `[3, 1, 2]` | the ordinary case |
| `root = [20, 8, 22, 5, 3, 4, 25, None, None, 10, 14]` | `[5, 10, 4, 14, 25]` | tie at the deepest row |
| `root = [1]` | `[1]` | one node |
| `root = [1, 2, None, 3]` | `[3, 2, 1]` | left spine |

**Common wrong turn here:** no tie test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the columns for the second tree.
- **At step 5:** the real algorithmic difficulty. Which node does an overwrite keep?
- **At step 7:** an implementation problem. Overwrite on every visit.
