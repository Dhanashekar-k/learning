# Construct a BT from Postorder and Inorder: model 7-step loop

[Construct Binary Tree from Inorder and Postorder Traversal (LeetCode 106, Striver A2Z item)](https://leetcode.com/problems/construct-binary-tree-from-inorder-and-postorder-traversal/) · Day 16, optional · Tools allowed: Days 1 to 16 (tree depth-first search, Day 16)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 3000; distinct values [Likely].
- Searching the root in inorder each time is O(n^2) worst case; a value-to-index map makes it O(n) [Certain].

**Common wrong turn here:** taking the root from the front of postorder (it is the last element).

## 2. Contract
- **Input:** `inorder`, `postorder`.
- **Output:** the root of the unique tree with these traversals [Certain].
- **Edge cases the output must handle:**
  - one node;
  - a left chain;
  - a right chain.

**Common wrong turn here:** building the left subtree before the right when consuming postorder from the end.

## 3. Brute force
Recursion on slices: the root is postorder[-1]; find it in inorder with index(); recurse on the slices. Time O(n^2), space O(n^2) for slices [Certain].

**Common wrong turn here:** slicing postorder with the wrong sizes.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Searching the root in inorder and slicing both lists repeats linear work at every level, though a value-to-index map finds the root in O(1) and index bounds replace slices.

**Common wrong turn here:** not naming the map and the bounds.

## 6. Tool and invariant
> Consume postorder from the end; each value becomes the root of the inorder range [lo, hi]; build the right subtree first (it precedes the root at the end of postorder), then the left.

**Common wrong turn here:** building the left subtree first while consuming postorder from the end.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. pos = {v: i for i, v in enumerate(inorder)}; k = n − 1.
2. build(lo, hi): root = postorder[k]; k −= 1; right = build(mid + 1, hi); left = build(lo, mid − 1).
3. Return build(0, n − 1).

| Input | Expected | What it catches |
|---|---|---|
| `inorder = [9, 3, 15, 20, 7], postorder = [9, 15, 7, 20, 3]` | `[3, 9, 20, None, None, 15, 7]` | the ordinary case |
| `inorder = [-1], postorder = [-1]` | `[-1]` | one node |
| `inorder = [3, 2, 1], postorder = [3, 2, 1]` | `[1, 2, None, 3]` | left chain |
| `inorder = [1, 2, 3], postorder = [3, 2, 1]` | `[1, None, 2, None, 3]` | right chain |

**Common wrong turn here:** no chain test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the root and the two inorder ranges for the first test.
- **At step 5:** the real algorithmic difficulty. What does inorder tell you once the root is known?
- **At step 7:** an implementation problem. Build right before left.
