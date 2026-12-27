# 1325. Delete Leaves With a Given Value: model 7-step loop

[LeetCode 1325](https://leetcode.com/problems/delete-leaves-with-a-given-value/) · Day 18, mixed (unlabelled practice) · Best tool: post-order DFS, taught on Day 16.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 3000 nodes; values from 1 to 1000 [Likely].
- Repeating "delete current target leaves" passes until nothing changes is O(n·h): passes, but O(n) exists [Certain].

**Common wrong turn here:** a single top-down pass, which misses parents that become target leaves after their children are deleted.

## 2. Contract
- **Input:** `root` and `target`.
- **Output:** the root after repeatedly deleting leaves whose value equals target, until none remain; possibly None [Certain].
- **Edge cases the output must handle:**
  - the whole tree disappears;
  - a chain of target values above a target leaf;
  - target values that are not leaves (stay);
  - target absent.

**Common wrong turn here:** returning the original root object when the root itself was deleted.

## 3. Brute force
Repeat: one traversal removes every current leaf with the target value; stop when a pass removes nothing. Time O(n·h), space O(h) [Certain].

**Common wrong turn here:** stopping after one pass.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** BFS from the top, which processes parents before their children.

## 5. Redundancy
> The repeated passes re-walk the tree once per layer of deletions, though processing children before parents (post-order) settles each subtree completely before its parent is judged.

**Common wrong turn here:** "passes repeat" without the children-first ordering.

## 6. Tool and invariant
> Post-order: replace each child with the result of cleaning it, then delete the node (return None) if it is now a leaf with the target value; when a node is judged, its subtrees are already final.

**Common wrong turn here:** checking leafness before cleaning the children.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If node is None, return None.
2. `node.left = clean(node.left)`; `node.right = clean(node.right)`.
3. Return None if `node` is now a leaf with value target, else `node`.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 3, 2, None, 2, 4], target = 2` | `[1, None, 3, None, 4]` | a parent becomes a target leaf |
| `root = [1, 3, 3, 3, 2], target = 3` | `[1, 3, None, None, 2]` | a target value that is not a leaf stays |
| `root = [1, 2, None, 2, None, 2], target = 2` | `[1]` | a chain of target values |
| `root = [1, 1, 1], target = 1` | `[]` | everything goes |
| `root = [1, 2, 3], target = 1` | `[1, 2, 3]` | target only at an internal node |

**Common wrong turn here:** no test where the root is deleted.

## If you got stuck
- **At step 3:** a comprehension gap. Delete leaves in the first test by hand, round by round.
- **At step 5:** the real algorithmic difficulty here is small: children first, then the parent.
- **At step 7:** an implementation problem. Assign the cleaned children back before testing leafness.
