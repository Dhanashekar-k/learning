# Minimum multiplications to reach end: model 7-step loop

[Minimum Multiplications to reach End (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/minimum-multiplications-to-reach-end/1) · Day 25, optional · Tools allowed: Days 1 to 25 (union-find and Dijkstra, Day 25); BFS shortest paths are taught on Day 23

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: one step replaces x by (x · arr[i]) mod 100000; return the fewest steps from start to end, 0 if they are equal, −1 if impossible; signature `minimumMultiplications(self, arr, start, end)` [Unclear].

## 1. Constraints
- States are residues 0..99999; arr has up to 10^4 values [Unclear].
- BFS over residues is O(10^5 · n); with large n that is slow in Python, but states stop the search early in practice [Likely].

**Common wrong turn here:** greedy choice of the largest multiplier.

## 2. Contract
- **Input:** `arr`, start, end.
- **Output:** the fewest steps, or −1 [Certain].
- **Edge cases the output must handle:**
  - start = end (0);
  - a multiplier of 0 (everything collapses to 0);
  - end unreachable.

**Common wrong turn here:** forgetting the modulus.

## 3. Brute force
Dijkstra with a heap over residues, treating each step as weight 1 (the method the sheet teaches here). Time O(10^5 · n · log 10^5), space O(10^5) [Certain].

**Common wrong turn here:** not marking residues, which revisits them forever.

## 4. Target complexity
O(10^5 · n) with BFS [Certain].

**Common wrong turn here:** the log factor of a heap.

## 5. Redundancy
> Every step costs 1, so the heap in Dijkstra only ever holds two distinct distances and its ordering work is wasted; a plain FIFO queue gives the same order.

**Common wrong turn here:** not naming unit weights.

## 6. Tool and invariant
> Residues leave the BFS queue in nondecreasing step count, and a residue is marked when first reached, so its first step count is the minimum.

**Common wrong turn here:** checking for end only when popping and returning late (fine) or never checking start = end (wrong).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If start = end return 0; dist = [−1] · 100000.
2. BFS from start over x · a mod 100000.
3. Return the step count when end is first reached, else −1.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [2, 5, 7], start = 3, end = 30` | `2` | the ordinary case |
| `arr = [3, 4, 65], start = 7, end = 66175` | `4` | wraps around the modulus |
| `arr = [2], start = 1, end = 1` | `0` | start equals end |
| `arr = [0], start = 5, end = 3` | `-1` | collapses to 0 |

**Common wrong turn here:** no start-equals-end test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the second test step by step.
- **At step 5:** the real algorithmic difficulty. What does a heap buy you when every edge costs 1?
- **At step 7:** an implementation problem. Handle start = end first.
