# 1579. Remove Max Number of Edges to Keep Graph Fully Traversable: model 7-step loop

[LeetCode 1579](https://leetcode.com/problems/remove-max-number-of-edges-to-keep-graph-fully-traversable/) · Day 40, optional · Tools allowed: Days 1 to 40 (spanning trees, bridges and ordering, Day 40)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5, edges ≤ 10^5 [Likely].
- Two union-finds, O(E α(n)) [Certain].

**Common wrong turn here:** processing type 1 and 2 edges before shared type 3 edges.

## 2. Contract
- **Input:** n, `edges` [type, u, v] (1 Alice only, 2 Bob only, 3 both).
- **Output:** the most edges removable while both stay connected, or −1 [Certain].
- **Edge cases the output must handle:**
  - one person disconnected (−1);
  - n = 1 (remove everything);
  - redundant shared edges.

**Common wrong turn here:** counting a type-3 edge twice.

## 3. Brute force
Try every subset of edges to keep; take the smallest that connects both. Time O(2^E · E), space O(n) [Certain].

**Common wrong turn here:** checking connectivity for only one person.

## 4. Target complexity
O(E α(n)) [Certain].

**Common wrong turn here:** nothing faster: every edge is read.

## 5. Redundancy
> Subsets ignore that each person needs a spanning forest, and a type-3 edge serves both at once, so a greedy that takes useful type-3 edges first and then completes each person's forest keeps the fewest edges.

**Common wrong turn here:** not naming 'type 3 first'.

## 6. Tool and invariant
> Two union-finds track Alice's and Bob's components; an edge is kept exactly when it merges two components for someone who can use it, with type 3 edges processed first.

**Common wrong turn here:** using a type-3 edge only in Alice's structure.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort edges with type 3 first.
2. Keep an edge if it merges components in the structures it serves.
3. Both fully connected → E − kept, else −1.

| Input | Expected | What it catches |
|---|---|---|
| `n = 4, edges = [[3, 1, 2], [3, 2, 3], [1, 1, 3], [1, 2, 4], [1, 1, 2], [2, 3, 4]]` | `2` | the ordinary case |
| `n = 4, edges = [[3, 1, 2], [3, 2, 3], [1, 1, 4], [2, 1, 4]]` | `0` | nothing spare |
| `n = 4, edges = [[3, 2, 3], [1, 1, 2], [2, 3, 4]]` | `-1` | disconnected |
| `n = 1, edges = []` | `0` | one node |

**Common wrong turn here:** no disconnected test.

## If you got stuck
- **At step 3:** a comprehension gap. Which edges are redundant in the first test?
- **At step 5:** the real algorithmic difficulty. Why does a shared edge deserve priority?
- **At step 7:** an implementation problem. Process type 3 first.
