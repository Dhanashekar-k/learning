# 1361. Validate Binary Tree Nodes: model 7-step loop

[LeetCode 1361](https://leetcode.com/problems/validate-binary-tree-nodes/) · Day 48 (live mock) · Tools allowed: Days 1 to 48 (in-degrees and BFS, Days 23 and 24; union-find, Day 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^4; leftChild[i], rightChild[i] in −1..n − 1 [Likely].
- One in-degree pass plus one traversal is O(n) [Certain].

**Common wrong turn here:** checking only that every node has in-degree ≤ 1, which misses cycles and multiple roots.

## 2. Contract
- **Input:** n, `leftChild`, `rightChild`.
- **Output:** `True` exactly when the links form one binary tree containing all n nodes [Certain].
- **Edge cases the output must handle:**
  - a node that is a child of two parents;
  - a cycle with no root;
  - two separate trees (two roots);
  - a node listed as both children of the same parent.

**Common wrong turn here:** assuming node 0 is the root.

## 3. Brute force
Try each node as the root; DFS from it, failing on a revisit; succeed if all n nodes are reached exactly once. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** treating revisits as harmless.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** topological sort over the whole graph without the root check (works, but more machinery).

## 5. Redundancy
> Trying every node as the root repeats the traversal, though the only possible root is the unique node with in-degree 0, so one traversal from it suffices.

**Common wrong turn here:** "traversals repeat" without identifying the root by in-degree.

## 6. Tool and invariant
> Valid exactly when every in-degree is ≤ 1, exactly one node has in-degree 0, and a traversal from that node reaches all n nodes (which rules out cycles disconnected from the root).

**Common wrong turn here:** forgetting the reachability check, which misses a separate cycle.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Count in-degrees; fail if any is 2 or more.
2. Find the single node with in-degree 0; fail if there are zero or several.
3. BFS from it; succeed if it visits n nodes.

| Input | Expected | What it catches |
|---|---|---|
| `n = 4, leftChild = [1, -1, 3, -1], rightChild = [2, -1, -1, -1]` | `True` | the ordinary case |
| `n = 4, leftChild = [1, -1, 3, -1], rightChild = [2, 3, -1, -1]` | `False` | node with two parents |
| `n = 2, leftChild = [1, 0], rightChild = [-1, -1]` | `False` | a cycle |
| `n = 4, leftChild = [1, -1, -1, 2], rightChild = [-1, -1, -1, -1]` | `False` | two trees |
| `n = 4, leftChild = [3, -1, 1, -1], rightChild = [-1, -1, 0, -1]` | `True` | root is not node 0 |
| `n = 4, leftChild = [1, 0, 3, -1], rightChild = [-1, -1, -1, -1]` | `False` | cycle plus a separate tree |

**Common wrong turn here:** no test where the root is not node 0.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the second test.
- **At step 5:** the real algorithmic difficulty here is small: the root is the in-degree-0 node.
- **At step 7:** an implementation problem. Check in-degrees, the single root, and reachability.
