# 2246. Longest Path With Different Adjacent Characters: model 7-step loop

[LeetCode 2246](https://leetcode.com/problems/longest-path-with-different-adjacent-characters/) · Day 44 · Tools allowed: Days 1 to 44 (tree DP keeping the two best child chains, Day 44).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; `parent[0] = −1` and the array describes a tree rooted at 0; lowercase labels [Likely].
- A search from every node is O(n^2) = 10^10: too slow. One post-order pass is O(n) [Certain].

**Common wrong turn here:** recursive DFS on a 10^5-deep path.

## 2. Contract
- **Input:** `parent` (a rooted tree) and `s` (one letter per node).
- **Output:** the number of nodes on the longest path where no two adjacent nodes share a letter [Certain].
- **Edge cases the output must handle:**
  - one node (1);
  - all letters equal (1);
  - the best path bends through a node (two child chains).

**Common wrong turn here:** counting edges instead of nodes.

## 3. Brute force
From every node, DFS along edges joining different letters and record the longest simple path. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** only following downward edges from each start, which misses paths that go up first.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** rerooting, which is more than needed.

## 5. Redundancy
> Searching from every node repeats the same chains, though every path has a highest node, where it joins at most two downward chains from children with a different letter, so each node needs only the lengths of its two best such chains.

**Common wrong turn here:** "searches repeat" without the highest-node decomposition.

## 6. Tool and invariant
> Post-order: `down[v]` = longest valid chain starting at v going down; for each child c with s[c] ≠ s[v], keep the two largest down[c]; the path through v has 1 + best1 + best2 nodes, and down[v] = 1 + best1.

**Common wrong turn here:** using chains from children with the same letter.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Children lists; a BFS order from the root.
2. Process nodes in reverse BFS order, tracking the top two child chains.
3. Return the best path found.

| Input | Expected | What it catches |
|---|---|---|
| `parent = [-1, 0, 0, 1, 1, 2], s = "abacbe"` | `3` | the ordinary case |
| `parent = [-1, 0, 0, 0], s = "aabc"` | `3` | bend through the root |
| `parent = [-1], s = "z"` | `1` | one node |
| `parent = [-1, 0], s = "aa"` | `1` | equal letters |
| `parent = [-1, 0, 1], s = "abc"` | `3` | a straight chain |

**Common wrong turn here:** no equal-letter test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first tree and mark valid edges.
- **At step 5:** the real algorithmic difficulty. Every path has a highest node; what does it combine?
- **At step 7:** an implementation problem. Reverse BFS order instead of recursion.
