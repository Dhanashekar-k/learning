# 863. All Nodes Distance K in Binary Tree: model 7-step loop

[LeetCode 863](https://leetcode.com/problems/all-nodes-distance-k-in-binary-tree/) · Day 27, mock interview · Best tool: parent links plus BFS (Days 17 and 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 500 nodes with unique values 0..500; target is a node in the tree; k from 0 to 1000 [Likely].
- Any O(n) method works; the difficulty is moving upward from the target [Certain].

**Common wrong turn here:** searching only the target's subtree.

## 2. Contract
- **Input:** `root`, the `target` node and k.
- **Output:** the values of all nodes exactly k edges from target, any order [Certain].
- **Edge cases the output must handle:**
  - k = 0 (the target itself);
  - k larger than any distance (empty);
  - nodes reached by going up and then down another branch.

**Common wrong turn here:** returning the target's value for k = 0 only when it is the root.

## 3. Brute force
Record parents and depths; for each node, compute its distance to target through their lowest common ancestor, keeping those at distance k. Time O(n·h), space O(n) [Certain].

**Common wrong turn here:** comparing depths only, which ignores the branch.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** BFS from every node.

## 5. Redundancy
> The brute force measures every node separately, though with parent links the tree is an undirected graph and a single BFS from target reaches every node at its true distance; stop at level k.

**Common wrong turn here:** "measurements repeat" without adding parent links.

## 6. Tool and invariant
> Record each node's parent, then BFS from target over left, right and parent with a visited set; after k levels the queue holds exactly the nodes at distance k.

**Common wrong turn here:** forgetting the visited set, so the BFS walks back to where it came from.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Iterative traversal to fill `parent`.
2. BFS from target for k levels.
3. Return the values in the queue.

| Input | Expected | What it catches |
|---|---|---|
| `root = [3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], target = 5, k = 2` | `[7, 4, 1]` | up and down |
| `root = [1], target = 1, k = 3` | `[]` | k too large |
| `root = [1], target = 1, k = 0` | `[1]` | k = 0 |
| `root = [0, 1, None, 3, 2], target = 2, k = 1` | `[1]` | the parent only |
| `root = [0, 2, 1, None, None, 3], target = 3, k = 3` | `[2]` | across the root |

**Common wrong turn here:** comparing order; the checker sorts.

## If you got stuck
- **At step 3:** a comprehension gap. In the first test, list the nodes two steps from 5.
- **At step 5:** the real algorithmic difficulty. Parent links turn the tree into a graph.
- **At step 7:** an implementation problem. Three neighbours and a visited set.
