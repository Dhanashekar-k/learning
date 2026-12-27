# 1319. Number of Operations to Make Network Connected: model 7-step loop

[LeetCode 1319](https://leetcode.com/problems/number-of-operations-to-make-network-connected/) · Test 4, cold · Best tool: counting components with union-find (Day 25) or DFS (Day 24), plus a counting argument.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5 computers; up to 10^5 cables, no repeated pairs [Likely].
- O(n + E) is needed; any search over rewiring sequences is hopeless [Certain].

**Common wrong turn here:** trying to decide which cables to move instead of counting.

## 2. Contract
- **Input:** n and `connections`.
- **Output:** the fewest cable moves needed to connect all computers, or −1 if impossible [Certain].
- **Edge cases the output must handle:**
  - fewer than n − 1 cables (−1, however they are placed);
  - already connected (0);
  - one computer and no cables (0).

**Common wrong turn here:** returning components − 1 without checking the cable count first.

## 3. Brute force
Searching over sequences of cable moves is exponential. The slow but correct baseline counts components by repeated edge scans (label propagation) and applies the counting rule below. Time O(n·E), space O(n) [Certain].

**Common wrong turn here:** a single labelling scan, which misses long chains.

## 4. Target complexity
O(n + E) [Certain].

**Common wrong turn here:** a BFS per computer.

## 5. Redundancy
> Simulating moves is unnecessary, though the answer depends only on two counts: with c components and at least n − 1 cables there are always enough spare cables, so the answer is c − 1.

**Common wrong turn here:** counting spare cables separately and taking a minimum, which the bound makes unnecessary.

## 6. Tool and invariant
> Union-find counts components (start at n, minus one per successful union); if cables < n − 1 the answer is −1, otherwise c − 1, because each move joins at most two components and a graph with at least n − 1 edges and c components has at least c − 1 edges inside cycles that can be moved.

**Common wrong turn here:** claiming "every redundant cable can be moved" without checking there are enough of them (the n − 1 bound guarantees it).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `len(connections) < n − 1`, return −1.
2. Union-find over the cables, counting components c.
3. Return c − 1.

| Input | Expected | What it catches |
|---|---|---|
| `n = 4, connections = [[0, 1], [0, 2], [1, 2]]` | `1` | the ordinary case |
| `n = 6, connections = [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3]]` | `2` | two isolated computers |
| `n = 6, connections = [[0, 1], [0, 2], [0, 3], [1, 2]]` | `-1` | too few cables |
| `n = 1, connections = []` | `0` | one computer |
| `n = 2, connections = []` | `-1` | no cable at all |
| `n = 3, connections = [[0, 1], [1, 2]]` | `0` | already connected |

**Common wrong turn here:** no too-few-cables test.

## If you got stuck
- **At step 3:** a comprehension gap. In the second test, which cables are spare and where can they go?
- **At step 5:** the real algorithmic difficulty. Prove that c − 1 moves are necessary and, with n − 1 cables, sufficient.
- **At step 7:** an implementation problem. Check the cable count before counting components.
