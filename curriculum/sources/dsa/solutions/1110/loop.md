# 1110. Delete Nodes And Return Forest: model 7-step loop

[LeetCode 1110](https://leetcode.com/problems/delete-nodes-and-return-forest/) · Day 46 (repair) · Tools allowed: Days 1 to 46 (post-order tree DFS, Day 16; hash sets, Day 3).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 1000 nodes with distinct values 1..1000; to_delete has distinct values from the tree [Likely].
- One traversal with a hash set is O(n) [Certain].

**Common wrong turn here:** deleting while iterating top-down, which loses children of deleted nodes.

## 2. Contract
- **Input:** `root`, `to_delete`.
- **Output:** the roots of the remaining forest after removing every node in to_delete, in any order [Certain].
- **Edge cases the output must handle:**
  - deleting the root;
  - deleting every node (empty list);
  - deleting a leaf (no new tree).

**Common wrong turn here:** adding a deleted node's children when they are also deleted.

## 3. Brute force
Repeatedly find and cut one node to delete, re-walking the whole forest each time. Time O(n · d), space O(n) [Certain].

**Common wrong turn here:** forgetting to detach the deleted node from its parent.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** searching to_delete as a list, O(d) per node.

## 5. Redundancy
> Re-walking the forest for each deletion repeats the traversal, though a single DFS can decide each node from one fact passed down (is the parent gone?) and one returned up (am I kept?).

**Common wrong turn here:** "walks repeat" without the two bits of information.

## 6. Tool and invariant
> DFS(node, parent_deleted) returns node or None; a kept node whose parent is deleted (or that is the root) becomes a forest root; children are processed before links are cut, so a deleted node's children see parent_deleted = True.

**Common wrong turn here:** cutting links before recursing into the children.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dele = set(to_delete)`.
2. DFS returning the node or None; set node.left/right from the children's returns.
3. Collect roots.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 3, 4, 5, 6, 7], to_delete = [3, 5]` | `[[1, 2, None, 4], [6], [7]]` | the ordinary case |
| `root = [1, 2, 4, None, 3], to_delete = [3]` | `[[1, 2, 4]]` | deleting a leaf |
| `root = [1, 2, 3], to_delete = [1]` | `[[2], [3]]` | deleting the root |
| `root = [1], to_delete = [1]` | `[]` | everything deleted |
| `root = [1, 2, None, 3], to_delete = [2]` | `[[1], [3]]` | deleting a middle node |

**Common wrong turn here:** no root-deletion test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the forest for the first test.
- **At step 5:** the real algorithmic difficulty. What does a node need from its parent and from its children?
- **At step 7:** an implementation problem. Recurse first, cut links after.
