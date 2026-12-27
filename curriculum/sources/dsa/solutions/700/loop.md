# 700. Search in a Binary Search Tree: model 7-step loop

[LeetCode 700](https://leetcode.com/problems/search-in-a-binary-search-tree/) · Day 17, optional · Tools allowed: Days 1 to 17 (breadth-first search and binary search trees, Day 17)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 5000 nodes; distinct values [Likely].
- Following the search path is O(h) [Certain].

**Common wrong turn here:** searching both subtrees, which ignores the BST order.

## 2. Contract
- **Input:** `root` of a BST, `val`.
- **Output:** the subtree rooted at the node with value val, or None [Certain].
- **Edge cases the output must handle:**
  - val at the root;
  - val absent;
  - a skewed tree (h = n).

**Common wrong turn here:** returning a boolean.

## 3. Brute force
Traverse the whole tree and return the node with value val. Time O(n), space O(h) [Certain].

**Common wrong turn here:** returning a copy instead of the node.

## 4. Target complexity
O(h) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> A full traversal visits nodes that cannot hold val, though at each node the BST order says val can only be in one subtree.

**Common wrong turn here:** not naming the BST invariant.

## 6. Tool and invariant
> Every node on the current path is the only place val could be: smaller values are left, larger right.

**Common wrong turn here:** going right when val is smaller.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. cur = root.
2. While cur and cur.val != val: go left or right.
3. Return cur.

| Input | Expected | What it catches |
|---|---|---|
| `root = [4, 2, 7, 1, 3], val = 2` | `[2, 1, 3]` | the ordinary case |
| `root = [4, 2, 7, 1, 3], val = 5` | `[]` | absent |
| `root = [4, 2, 7, 1, 3], val = 4` | `[4, 2, 7, 1, 3]` | root |
| `root = [1, None, 2], val = 2` | `[2]` | right child |

**Common wrong turn here:** no absent-value test.

## If you got stuck
- **At step 3:** a comprehension gap. Walk the first tree looking for 5.
- **At step 5:** the real algorithmic difficulty. What does the BST property rule out at each node?
- **At step 7:** an implementation problem. Return the node itself.
