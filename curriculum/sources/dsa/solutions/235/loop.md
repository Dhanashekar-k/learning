# 235. Lowest Common Ancestor of a Binary Search Tree: model 7-step loop

[LeetCode 235](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/) · Day 17, core · Tools allowed: Days 1 to 17 (BST ordering, Day 17).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 nodes; unique values; p ≠ q, both present [Likely].
- The general-tree method (Day 16) is O(n); the ordering allows O(h) with O(1) space [Certain].

**Common wrong turn here:** ignoring the BST property and running the general LCA.

## 2. Contract
- **Input:** a BST `root` and nodes `p`, `q`.
- **Output:** their lowest common ancestor (a node may be its own ancestor) [Certain].
- **Edge cases the output must handle:**
  - p is an ancestor of q;
  - p and q on different sides of the root;
  - both in the same deep subtree.

**Common wrong turn here:** assuming `p.val < q.val`.

## 3. Brute force
Run the general binary-tree LCA (post-order search) without using the ordering. Time O(n), space O(h) [Certain].

**Common wrong turn here:** comparing node identity before using values to steer.

## 4. Target complexity
O(h) time, O(1) space [Certain].

**Common wrong turn here:** recursion, which is fine but uses O(h) stack.

## 5. Redundancy
> The general method searches both subtrees everywhere, though in a BST the values alone say whether both targets lie left, both lie right, or they split at the current node.

**Common wrong turn here:** "searching both sides is wasteful" without the three-way case split.

## 6. Tool and invariant
> Walk down from the root: if both values are smaller than the node go left, if both are larger go right, otherwise (they split, or one equals the node) the node is the LCA; the LCA is always in the current subtree.

**Common wrong turn here:** using `≤` when deciding to go left, which walks past the answer when p equals the node.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `node = root`.
2. While True: if `p.val < node.val and q.val < node.val` go left; elif both greater go right; else return node.
3. (The loop always returns, since both nodes exist.)

| Input | Expected | What it catches |
|---|---|---|
| `root = [6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], p = 2, q = 8` | `6` | split at the root |
| `root = [6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], p = 2, q = 4` | `2` | an ancestor of the other |
| `root = [2, 1], p = 2, q = 1` | `2` | the root is one of them |
| `root = [6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], p = 3, q = 5` | `4` | split deep down |
| `root = [6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], p = 5, q = 0` | `2` | p larger than q |

**Common wrong turn here:** never testing with p greater than q.

## If you got stuck
- **At step 3:** a comprehension gap. Mark p and q on the first test's tree and walk down from the root.
- **At step 5:** the real algorithmic difficulty here is small: the first node where the two values split is the answer.
- **At step 7:** an implementation problem. Strict comparisons in both "go" branches.
