# 110. Balanced Binary Tree: model 7-step loop

[LeetCode 110](https://leetcode.com/problems/balanced-binary-tree/) · Day 16, core · Tools allowed: Days 1 to 16 (tree DFS returning values, Day 16).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 5000 nodes [Likely].
- Heights from scratch at every node is O(n·h), about 1.25·10^7 on a path: slow in Python. One post-order pass is O(n) [Certain].

**Common wrong turn here:** checking balance only at the root.

## 2. Contract
- **Input:** the root of a binary tree (possibly empty).
- **Output:** `True` if at every node the heights of the two subtrees differ by at most 1 [Certain].
- **Edge cases the output must handle:**
  - empty tree (balanced);
  - a tree balanced at the root but not below it;
  - a path of three nodes.

**Common wrong turn here:** comparing the minimum and maximum leaf depths, which is a different (stricter) property.

## 3. Brute force
For every node, compute both subtree heights from scratch and compare. Time O(n·h), space O(h) [Certain].

**Common wrong turn here:** stopping after the root's check passes.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** caching heights in a dictionary and still running a second pass, when one pass returns both facts.

## 5. Redundancy
> The brute force recomputes subtree heights at every ancestor, though a post-order pass can return each subtree's height and whether it is balanced in a single value.

**Common wrong turn here:** "heights repeat" without folding the balance check into the height function.

## 6. Tool and invariant
> A post-order function returns the subtree's height, or −1 if any node inside it is unbalanced; a node is unbalanced if either child returned −1 or their heights differ by more than 1.

**Common wrong turn here:** forgetting to propagate −1 from a child, so an unbalanced subtree is masked by a balanced parent.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `h(None) = 0`.
2. `h(node)`: `l = h(left)`, `r = h(right)`; if either is −1 or `|l − r| > 1`, return −1; else `1 + max(l, r)`.
3. Return `h(root) != −1`.

| Input | Expected | What it catches |
|---|---|---|
| `root = [3, 9, 20, None, None, 15, 7]` | `True` | the ordinary case |
| `root = [1, 2, 2, 3, 3, None, None, 4, 4]` | `False` | unbalanced at the root |
| `root = []` | `True` | empty |
| `root = [1, None, 2, None, 3]` | `False` | a path of three |
| `root = [1, 2, 2, 3, None, None, 3, 4, None, None, 4]` | `False` | balanced at the root, not below |

**Common wrong turn here:** testing only trees that are unbalanced at the root.

## If you got stuck
- **At step 3:** a comprehension gap. Write each node's subtree heights on the fifth test.
- **At step 5:** the real algorithmic difficulty. Return height and balance together (−1 as the "unbalanced" signal).
- **At step 7:** an implementation problem. Propagate −1 before comparing heights.
