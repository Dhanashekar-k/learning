# Minimum time taken to burn the BT from a given Node: model 7-step loop

[Minimum time taken to burn the BT from a given Node (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/minimum-time-taken-to-burn-the-bt-from-a-given-node?category=faqs--medium&source=strivers-a2z-dsa-sheet) · Day 17, optional · Tools allowed: Days 1 to 17 (breadth-first search and binary search trees, Day 17)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: values are distinct; fire starts at the node with value `start` and spreads to parent and children each second; return the seconds until every node burns; signature `timeToBurnTree(self, root, start)` [Unclear]. It is LeetCode 2385 under another name.

## 1. Constraints
- 1 to 10^5 nodes [Unclear].
- Parent map plus BFS, O(n) [Certain].

**Common wrong turn here:** spreading only downward from the start.

## 2. Contract
- **Input:** `root`, `start`.
- **Output:** the time until the whole tree is burning [Certain].
- **Edge cases the output must handle:**
  - start is the root;
  - start is a leaf;
  - one node (0).

**Common wrong turn here:** counting nodes instead of seconds.

## 3. Brute force
For every node v compute dist(start, v) through the lowest common ancestor using depths and parent walks; take the maximum. Time O(n · h), space O(n) [Certain].

**Common wrong turn here:** treating the tree as directed.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Computing each distance separately re-walks the same ancestors, though one BFS from start over the tree viewed as an undirected graph gives all distances at once.

**Common wrong turn here:** not naming the parent links that make it undirected.

## 6. Tool and invariant
> With parent pointers recorded, BFS layer t holds exactly the nodes that catch fire at second t; the answer is the last layer index.

**Common wrong turn here:** marking nodes visited when popped, which double-counts.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build a parent map and find the start node.
2. BFS over left, right and parent.
3. Return the number of layers minus one.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 3, 4, None, 5, 6], start = 3` | `3` | the ordinary case |
| `root = [1, 2, 3, None, None, None, 4], start = 1` | `2` | start at the root |
| `root = [7], start = 7` | `0` | one node |
| `root = [1, 2, None, 3, None, 4], start = 4` | `3` | start at a leaf |

**Common wrong turn here:** no leaf-start test.

## If you got stuck
- **At step 3:** a comprehension gap. Simulate the fire on the first tree.
- **At step 5:** the real algorithmic difficulty. What extra links does the fire use?
- **At step 7:** an implementation problem. Mark nodes when they are pushed.
