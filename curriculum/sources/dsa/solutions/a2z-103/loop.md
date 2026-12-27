# Inorder successor and predecessor in BST: model 7-step loop

[Inorder successor and predecessor in BST (Striver A2Z item; LeetCode 285 is the successor half)](https://leetcode.com/problems/inorder-successor-in-bst/) · Day 17, optional · Tools allowed: Days 1 to 17 (binary search trees, Day 17)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `succPredBST(self, root, key)` returning [predecessor, successor] values (−1 when missing) for a key that may or may not be in the tree [Unclear]. LeetCode 285 (premium) asks only for the successor node.

## 1. Constraints
- 1 to 10^5 nodes; distinct values [Unclear].
- One walk per answer, O(h) [Certain].

**Common wrong turn here:** returning the key's neighbours in level order.

## 2. Contract
- **Input:** `root`, `key`.
- **Output:** [largest value < key, smallest value > key] [Certain].
- **Edge cases the output must handle:**
  - key absent;
  - key is the minimum (no predecessor);
  - key is the maximum (no successor).

**Common wrong turn here:** returning key itself when present.

## 3. Brute force
Inorder list, then scan for the neighbours. Time O(n), space O(n) [Certain].

**Common wrong turn here:** scanning an unsorted traversal.

## 4. Target complexity
O(h) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> The full traversal visits nodes that cannot be neighbours, though one walk per side, remembering the last node where it turned, finds each neighbour.

**Common wrong turn here:** not naming the candidate updated on the walk.

## 6. Tool and invariant
> For the successor: walking down, a node with value > key is a candidate (take it and go left); otherwise go right. The predecessor is symmetric.

**Common wrong turn here:** using ≥ for the successor, which returns key itself.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Successor walk with strict >.
2. Predecessor walk with strict <.
3. Return [pred, succ].

| Input | Expected | What it catches |
|---|---|---|
| `root = [50, 30, 70, 20, 40, 60, 80], key = 65` | `[60, 70]` | absent key |
| `root = [50, 30, 70, 20, 40, 60, 80], key = 50` | `[40, 60]` | the root |
| `root = [50, 30, 70], key = 30` | `[-1, 50]` | minimum |
| `root = [50, 30, 70], key = 70` | `[50, -1]` | maximum |

**Common wrong turn here:** no maximum-key test.

## If you got stuck
- **At step 3:** a comprehension gap. Find both neighbours of 50 in the first tree.
- **At step 5:** the real algorithmic difficulty. Where can the successor of a node be?
- **At step 7:** an implementation problem. Strict comparisons.
