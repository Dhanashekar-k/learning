# Construct a BST from a preorder traversal: model 7-step loop

[Construct Binary Search Tree from Preorder Traversal (LeetCode 1008, Striver A2Z item)](https://leetcode.com/problems/construct-binary-search-tree-from-preorder-traversal/) · Day 17, optional · Tools allowed: Days 1 to 17 (binary search trees, Day 17)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 100; distinct values up to 1000 [Likely].
- Inserting each value is O(n^2) in the worst case; the bound method is O(n) [Certain].

**Common wrong turn here:** sorting to get inorder and then building, which ignores the cheaper bound trick.

## 2. Contract
- **Input:** `preorder`.
- **Output:** the root of the BST with that preorder [Certain].
- **Edge cases the output must handle:**
  - one value;
  - increasing values (right chain);
  - decreasing values (left chain).

**Common wrong turn here:** building a balanced tree (the shape is fixed by preorder).

## 3. Brute force
Insert the values one by one into a BST. Time O(n^2) worst case, space O(n) [Certain].

**Common wrong turn here:** inserting in sorted order instead of preorder.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Repeated insertion re-walks the tree from the root for each value, though consuming preorder left to right with an upper bound per recursive call places each value exactly once.

**Common wrong turn here:** not naming the upper bound.

## 6. Tool and invariant
> build(bound) takes the next preorder value if it is below bound, makes it the root, builds its left subtree with bound = root.val and its right subtree with the same outer bound.

**Common wrong turn here:** using a lower bound only, which cannot stop the left subtree.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. i = 0.
2. build(bound): stop if i == n or preorder[i] > bound; else create node, build left (bound = val), build right (bound).
3. Return build(∞).

| Input | Expected | What it catches |
|---|---|---|
| `preorder = [8, 5, 1, 7, 10, 12]` | `[8, 5, 10, 1, 7, None, 12]` | the ordinary case |
| `preorder = [1, 3]` | `[1, None, 3]` | right child |
| `preorder = [5]` | `[5]` | one value |
| `preorder = [3, 2, 1]` | `[3, 2, None, 1]` | left chain |

**Common wrong turn here:** no left-chain test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the tree for [8, 5, 1, 7, 10, 12].
- **At step 5:** the real algorithmic difficulty. Which values belong to a node's left subtree in preorder?
- **At step 7:** an implementation problem. Pass the upper bound down.
