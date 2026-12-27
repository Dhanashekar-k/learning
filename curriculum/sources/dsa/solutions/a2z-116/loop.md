# Boundary Traversal: model 7-step loop

[Boundary of Binary Tree (LeetCode 545, Striver A2Z item)](https://leetcode.com/problems/boundary-of-binary-tree/) · Day 17, optional · Tools allowed: Days 1 to 17 (breadth-first search and binary search trees, Day 17)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

LeetCode 545 is a premium problem; its exact rules and limits were not checked [Unclear]. Rules used: root, then the left boundary without leaves, then all leaves left to right, then the right boundary without leaves in reverse; a root with no left child has an empty left boundary (same for right).

## 1. Constraints
- 1 to 10^4 nodes [Unclear].
- Three walks plus a leaf traversal, O(n) [Certain].

**Common wrong turn here:** listing a leaf twice when it is also on a boundary.

## 2. Contract
- **Input:** `root`.
- **Output:** the anti-clockwise boundary values starting at the root [Certain].
- **Edge cases the output must handle:**
  - root only;
  - root without a left child;
  - a boundary path that turns.

**Common wrong turn here:** including the root in the leaves when it has children.

## 3. Brute force
Compute each node's role by scanning: mark the left boundary path and right boundary path, collect leaves by DFS, then assemble with duplicate checks by node identity. Time O(n), space O(n) [Certain].

**Common wrong turn here:** deduplicating by value, which breaks with repeated values.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Marking roles in a separate structure stores every node, though three short walks (left edge, leaves, right edge) produce the boundary in order directly.

**Common wrong turn here:** no big-O gain; the walks are simpler.

## 6. Tool and invariant
> Left edge: from root.left follow left (else right) children, adding non-leaves; leaves: in-order DFS adding leaves; right edge: from root.right follow right (else left), adding non-leaves, then reverse.

**Common wrong turn here:** following only left pointers on the left edge, which stops early when a node has only a right child.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Add root (if it is not a leaf, otherwise it is the whole answer).
2. Left edge, leaves, reversed right edge.
3. Return the list.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, None, 2, 3, 4]` | `[1, 3, 4, 2]` | no left child |
| `root = [1, 2, 3, 4, 5, 6, None, None, None, 7, 8, 9, 10]` | `[1, 2, 4, 7, 8, 9, 10, 6, 3]` | the ordinary case |
| `root = [1]` | `[1]` | root only |
| `root = [1, 2]` | `[1, 2]` | one leaf |

**Common wrong turn here:** no 'root only' test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the boundary of the second tree with a finger.
- **At step 5:** the real algorithmic difficulty. Which nodes belong to which of the three parts?
- **At step 7:** an implementation problem. Exclude leaves from both edges.
