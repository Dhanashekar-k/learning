# 968. Binary Tree Cameras: model 7-step loop

[LeetCode 968](https://leetcode.com/problems/binary-tree-cameras/) · Day 44 · Tools allowed: Days 1 to 44 (DP or greedy on trees, Days 32 and 44).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 1000 nodes; every value is 0 [Likely].
- 2^n camera sets is impossible; a post-order pass is O(n) [Certain].

**Common wrong turn here:** placing cameras on leaves, which wastes coverage.

## 2. Contract
- **Input:** `root`. A camera at a node covers the node, its parent and its children.
- **Output:** the minimum number of cameras covering every node [Certain].
- **Edge cases the output must handle:**
  - one node (1);
  - an uncovered root after the pass (needs its own camera);
  - a path of length 2 or 3.

**Common wrong turn here:** forgetting to check the root at the end.

## 3. Brute force
Try every subset of nodes in increasing size and return the first that covers all nodes. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** checking coverage of children only.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** BFS from the root placing cameras greedily top-down.

## 5. Redundancy
> Searching subsets ignores that a leaf's parent is always at least as good a camera spot as the leaf itself, so a bottom-up pass can decide each node from three possible states of its children.

**Common wrong turn here:** "subsets are many" without the bottom-up exchange argument.

## 6. Tool and invariant
> Post-order states: 0 = not covered, 1 = covered without camera, 2 = has camera; a node gets a camera if any child is 0, is covered if any child has a camera, else reports 0 (its parent will cover it); null children count as covered.

**Common wrong turn here:** treating null children as "not covered", which forces cameras on leaves.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Post-order with states; count cameras.
2. Apply the three rules in order: any child 0 → camera; any child 2 → covered; else 0.
3. Add one camera if the root reports 0.

| Input | Expected | What it catches |
|---|---|---|
| `root = [0, 0, None, 0, 0]` | `1` | the ordinary case |
| `root = [0, 0, None, 0, None, 0, None, None, 0]` | `2` | a long path |
| `root = [0]` | `1` | one node |
| `root = [0, 0]` | `1` | root plus a child |
| `root = [0, 0, 0, 0, 0, 0, 0]` | `2` | full tree of 7 |

**Common wrong turn here:** no single-node test.

## If you got stuck
- **At step 3:** a comprehension gap. Place cameras on the second tree by hand.
- **At step 5:** the real algorithmic difficulty. Why is a leaf's parent always the better camera spot?
- **At step 7:** an implementation problem. Null children are covered; check the root last.
