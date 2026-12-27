# Insert a given node in BST: model 7-step loop

[Insert into a Binary Search Tree (LeetCode 701, Striver A2Z item)](https://leetcode.com/problems/insert-into-a-binary-search-tree/) · Day 17, optional · Tools allowed: Days 1 to 17 (binary search trees, Day 17)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 to 10^4 nodes; val not already present [Likely].
- Walk to a null child, O(h) [Certain].

**Common wrong turn here:** rebalancing (any valid BST is accepted; the leaf insertion is simplest).

## 2. Contract
- **Input:** `root`, `val`.
- **Output:** the root of a BST containing val (any valid shape accepted) [Certain].
- **Edge cases the output must handle:**
  - empty tree;
  - val smaller than all;
  - val larger than all.

**Common wrong turn here:** returning the new node instead of the root.

## 3. Brute force
Inorder values plus val, sorted, rebuilt as a balanced BST. Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** rebuilding from unsorted values.

## 4. Target complexity
O(h) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Rebuilding the tree touches every node, though the BST order sends val down one path to an empty child slot where it can be attached.

**Common wrong turn here:** not naming the empty slot.

## 6. Tool and invariant
> Descend by comparison; the first missing child on the path is where val keeps every ordering relation.

**Common wrong turn here:** attaching at the first node instead of at a null child.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Empty tree → TreeNode(val).
2. Walk down until the needed child is None.
3. Attach and return root.

| Input | Expected | What it catches |
|---|---|---|
| `root = [4, 2, 7, 1, 3], val = 5` | `[4, 2, 7, 1, 3, 5]` | the ordinary case |
| `root = [], val = 5` | `[5]` | empty |
| `root = [40, 20, 60, 10, 30, 50, 70], val = 25` | `[40, 20, 60, 10, 30, 50, 70, None, None, 25]` | deeper |
| `root = [2], val = 1` | `[2, 1]` | left of the root |

**Common wrong turn here:** no empty-tree test.

## If you got stuck
- **At step 3:** a comprehension gap. Insert 25 into the third tree by hand.
- **At step 5:** the real algorithmic difficulty. Where can a new value go without moving anything?
- **At step 7:** an implementation problem. Return the original root.
