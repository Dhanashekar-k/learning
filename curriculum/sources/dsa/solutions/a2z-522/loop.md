# Floyd warshall algorithm: model 7-step loop

[Floyd Warshall (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/implementing-floyd-warshall2042/1) · Day 39, optional · Tools allowed: Days 1 to 39 (shortest paths beyond Dijkstra, Day 39)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: an n × n matrix with −1 meaning no edge and non-negative weights otherwise; update it in place to shortest distances, keeping −1 for unreachable pairs; signature `shortestDistance(self, matrix)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 100 [Unclear].
- O(n³) = 10^6 [Certain].

**Common wrong turn here:** looping k innermost (k must be the outer loop).

## 2. Contract
- **Input:** `matrix`, modified in place.
- **Output:** nothing; matrix holds all-pairs shortest distances [Certain].
- **Edge cases the output must handle:**
  - no edges (only the diagonal);
  - an indirect path shorter than a direct edge;
  - unreachable pairs (−1).

**Common wrong turn here:** treating −1 as a weight.

## 3. Brute force
Bellman-Ford from every source. Time O(n² · E), space O(n²) [Certain].

**Common wrong turn here:** forgetting the diagonal zeros.

## 4. Target complexity
O(n³) [Certain].

**Common wrong turn here:** O(n · E log n) with n Dijkstras (better for sparse graphs).

## 5. Redundancy
> Running a single-source algorithm n times repeats overlapping work, though allowing intermediate vertices one at a time (k = 0..n − 1) updates every pair in one sweep per k.

**Common wrong turn here:** not naming 'intermediate vertices up to k'.

## 6. Tool and invariant
> After the k-th outer iteration, d[i][j] is the shortest path using only intermediates from {0..k}.

**Common wrong turn here:** putting k in the inner loop.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Convert −1 to ∞ (diagonal 0).
2. For k, i, j: relax d[i][j] through k.
3. Write back, ∞ → −1.

| Input | Expected | What it catches |
|---|---|---|
| `matrix = [[0, 25], [-1, 0]]` | `[[0, 25], [-1, 0]]` | one-way edge |
| `matrix = [[0, 1, 43], [1, 0, 6], [-1, -1, 0]]` | `[[0, 1, 7], [1, 0, 6], [-1, -1, 0]]` | indirect beats direct |
| `matrix = [[0]]` | `[[0]]` | one vertex |
| `matrix = [[0, -1, -1], [2, 0, -1], [-1, 3, 0]]` | `[[0, -1, -1], [2, 0, -1], [5, 3, 0]]` | chain |

**Common wrong turn here:** no unreachable-pair test.

## If you got stuck
- **At step 3:** a comprehension gap. Run k = 1 on the second test by hand.
- **At step 5:** the real algorithmic difficulty. What does iteration k allow?
- **At step 7:** an implementation problem. Keep k outermost.
