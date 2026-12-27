# Print root to leaf path in BT: model 7-step loop

[Root to Leaf Paths (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/root-to-leaf-paths/1) · Day 17, optional · Tools allowed: Days 1 to 17 (breadth-first search and binary search trees, Day 17)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `Paths(self, root)` returning every root-to-leaf path as a list of values, leaves in left-to-right order [Unclear].

## 1. Constraints
- 1 to 10^4 nodes [Unclear].
- DFS with a path, O(n · h) for the output [Certain].

**Common wrong turn here:** ending paths at nodes with one child.

## 2. Contract
- **Input:** `root`.
- **Output:** all root-to-leaf value lists, leftmost leaf first [Certain].
- **Edge cases the output must handle:**
  - one node;
  - single-child nodes;
  - a skewed tree.

**Common wrong turn here:** returning leaves only.

## 3. Brute force
Parent map, then for each leaf in left-to-right order walk up to the root and reverse. Time O(n · h), space O(n) [Certain].

**Common wrong turn here:** collecting leaves in BFS order (not left to right).

## 4. Target complexity
O(n · h) [Certain].

**Common wrong turn here:** nothing faster: the output can be that large.

## 5. Redundancy
> Walking up from each leaf re-reads shared ancestors, though a DFS that extends one path and copies it at each leaf shares the prefix.

**Common wrong turn here:** no big-O gain; the DFS is simpler.

## 6. Tool and invariant
> The current path holds the values from the root to the current node; copy it when the node is a leaf; pop after both children.

**Common wrong turn here:** appending the path list itself instead of a copy.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. DFS left before right with a shared path.
2. Copy at leaves.
3. Pop on the way back.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 3, 4, 5]` | `[[1, 2, 4], [1, 2, 5], [1, 3]]` | the ordinary case |
| `root = [1]` | `[[1]]` | one node |
| `root = [1, None, 2]` | `[[1, 2]]` | single child |
| `root = [5, 3, 8, None, 4]` | `[[5, 3, 4], [5, 8]]` | uneven |

**Common wrong turn here:** no single-child test.

## If you got stuck
- **At step 3:** a comprehension gap. List the leaves of the first tree from left to right.
- **At step 5:** the real algorithmic difficulty. What does the DFS path hold at a leaf?
- **At step 7:** an implementation problem. Copy, then pop.
