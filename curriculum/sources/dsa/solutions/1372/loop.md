# 1372. Longest ZigZag Path in a Binary Tree: model 7-step loop

[LeetCode 1372](https://leetcode.com/problems/longest-zigzag-path-in-a-binary-tree/) · Day 34 (mixed set) · Tools allowed: Days 1 to 34 (tree DFS, Day 16; DP on trees, Day 33).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 5·10^4 nodes; values 1 to 100 [Likely].
- Walking a zigzag from every node is O(n · h), up to 2.5·10^9 on a path-shaped tree: too slow. One traversal is O(n) [Certain].
- The tree can be 5·10^4 deep, so recursive code needs a raised limit or an explicit stack [Certain].

**Common wrong turn here:** starting zigzags only at the root.

## 2. Contract
- **Input:** `root`.
- **Output:** the number of edges on the longest path that alternates left and right child moves, starting anywhere and going downward [Certain].
- **Edge cases the output must handle:**
  - one node (0);
  - a straight chain (1, a single edge);
  - the best zigzag starting deep in the tree.

**Common wrong turn here:** counting nodes instead of edges.

## 3. Brute force
From every node, walk the zigzag starting left and the one starting right, alternating until a child is missing. Time O(n · h), space O(1) besides the traversal [Certain].

**Common wrong turn here:** restarting the length at 0 instead of 1 when a zigzag turns the "wrong" way.

## 4. Target complexity
O(n) time, O(h) space [Certain].

**Common wrong turn here:** memoising the walks per (node, direction), which works but is heavier than passing lengths down.

## 5. Redundancy
> Walking a zigzag from every node re-walks the same edges, though the longest zigzag arriving at a node from its parent is one more than the parent's zigzag arriving from the opposite side, so one value per (node, arrival side) suffices.

**Common wrong turn here:** "walks overlap" without naming the arrival direction as part of the state.

## 6. Tool and invariant
> Push (node, `l`, `r`), where `l` is the zigzag length ending at the node by a left move and `r` by a right move; its left child gets `(r + 1, 0)` and its right child `(0, l + 1)`, and the answer is the largest value seen.

**Common wrong turn here:** passing `l + 1` to the left child, which extends a straight line.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Stack with (root, 0, 0); `best = 0`.
2. Pop; update best with l and r; push children with the swapped lengths.
3. Return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, None, 1, 1, 1, None, None, 1, 1, None, 1, None, None, None, 1]` | `3` | the ordinary case |
| `root = [1, 1, 1, None, 1, None, None, 1, 1, None, 1]` | `4` | starts below the root |
| `root = [1]` | `0` | one node |
| `root = [1, 2]` | `1` | one edge |
| `root = [1, None, 2, None, 3]` | `1` | a straight chain |

**Common wrong turn here:** no straight-chain test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the second tree and trace the length-4 zigzag.
- **At step 5:** the real algorithmic difficulty. What does a child need to know about how its parent was reached?
- **At step 7:** an implementation problem. Swap the lengths when going to a child; reset the other to 0.
