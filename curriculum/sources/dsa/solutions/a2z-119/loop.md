# Maximum Width of BT: model 7-step loop

[Maximum Width of Binary Tree (LeetCode 662, Striver A2Z item)](https://leetcode.com/problems/maximum-width-of-binary-tree/) · Day 17, optional · Tools allowed: Days 1 to 17 (breadth-first search and binary search trees, Day 17)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 3000 nodes [Likely].
- BFS with positional indices, O(n) [Certain].

**Common wrong turn here:** counting only the nodes present on a level (the null gaps between the ends count).

## 2. Contract
- **Input:** `root`.
- **Output:** the maximum over levels of (rightmost index − leftmost index + 1), indices as in a complete binary tree [Certain].
- **Edge cases the output must handle:**
  - a single node;
  - a zigzag deep tree (indices grow fast);
  - a level with only two far-apart nodes.

**Common wrong turn here:** measuring the width of the whole tree's columns.

## 3. Brute force
Level lists with None placeholders for missing children; width = distance between the first and last non-None entry. Time O(total placeholders), which can be exponential [Certain].

**Common wrong turn here:** dropping placeholders.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Placeholders store every missing position, though giving each node the index it would have in a complete tree (2i and 2i + 1 for children) yields each level's width from its first and last index.

**Common wrong turn here:** not naming the positional index.

## 6. Tool and invariant
> BFS stores (node, index); a level's width is last index − first index + 1; subtracting the level's first index before computing children keeps the numbers small.

**Common wrong turn here:** never normalising, which lets indices grow to 2^3000 in a skewed tree (Python survives, but it is slow).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Queue of (root, 0).
2. Per level: width from first and last; children get 2(i − first) and 2(i − first) + 1.
3. Return the maximum.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 3, 2, 5, 3, None, 9]` | `4` | the ordinary case |
| `root = [1, 3, 2, 5, None, None, 9, 6, None, 7]` | `7` | gaps count |
| `root = [1, 3, 2, 5]` | `2` | narrow bottom |
| `root = [1]` | `1` | one node |

**Common wrong turn here:** no 'gaps count' test.

## If you got stuck
- **At step 3:** a comprehension gap. Number the positions of the second tree as in a complete tree.
- **At step 5:** the real algorithmic difficulty. What index does a child get?
- **At step 7:** an implementation problem. Normalise per level.
