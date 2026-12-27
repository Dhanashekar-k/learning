# Children Sum Property in Binary Tree: model 7-step loop

[Children Sum Parent (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/children-sum-parent/1) · Day 16, optional · Tools allowed: Days 1 to 16 (tree depth-first search, Day 16)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: every non-leaf node's value equals the sum of its children's values (a missing child counts as 0); signature `isSumProperty(self, root)` returning a bool [Unclear]. The site returns 1 or 0.

## 1. Constraints
- 1 to 10^5 nodes [Unclear].
- One traversal [Certain].

**Common wrong turn here:** checking leaves too (they have no children to sum).

## 2. Contract
- **Input:** `root`.
- **Output:** `True` if the property holds at every non-leaf node [Certain].
- **Edge cases the output must handle:**
  - one node (True);
  - a node with one child;
  - a violation deep in the tree.

**Common wrong turn here:** comparing with the sum of all descendants.

## 3. Brute force
For each node, recompute its children's sum by looking them up through a level-order list. Time O(n), space O(n) [Certain].

**Common wrong turn here:** treating a missing child as a failure.

## 4. Target complexity
O(n) time, O(h) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Building a level-order list stores the whole tree, though each node only needs its own two children, which an iterative traversal reads directly.

**Common wrong turn here:** no time redundancy; the gain is memory.

## 6. Tool and invariant
> For every visited node with at least one child, node.val == (left.val or 0) + (right.val or 0).

**Common wrong turn here:** returning True as soon as one node satisfies it.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Traverse every node with a stack.
2. Check non-leaf nodes.
3. Return False at the first violation.

| Input | Expected | What it catches |
|---|---|---|
| `root = [10, 8, 2, 3, 5, 2]` | `True` | the ordinary case |
| `root = [1, 4, 3, 5]` | `False` | violation |
| `root = [7]` | `True` | one node |
| `root = [5, 5]` | `True` | one child |

**Common wrong turn here:** no single-child test.

## If you got stuck
- **At step 3:** a comprehension gap. Check each node of the first tree.
- **At step 5:** the real algorithmic difficulty. Which nodes does the rule apply to?
- **At step 7:** an implementation problem. Missing children count as zero.
