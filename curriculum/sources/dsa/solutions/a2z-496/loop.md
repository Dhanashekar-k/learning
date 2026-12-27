# Articulation point in graph: model 7-step loop

[Articulation Point (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/articulation-point2616/1) · Day 40, optional · Tools allowed: Days 1 to 40 (spanning trees, bridges and ordering, Day 40)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: an undirected graph (possibly disconnected) given as V and an edge list; return the sorted articulation points, or [−1] if there are none; signature `articulationPoints(self, V, edges)` [Unclear].

## 1. Constraints
- 1 ≤ V ≤ 10^5, E ≤ 10^5 [Unclear].
- Tarjan's low-link is O(V + E) [Certain].

**Common wrong turn here:** using the bridge test (low[v] > tin[u]) instead of ≥.

## 2. Contract
- **Input:** V, `edges`.
- **Output:** sorted articulation points, or [−1] [Certain].
- **Edge cases the output must handle:**
  - a cycle (none);
  - a path (all inner vertices);
  - the DFS root with one child (not a cut vertex).

**Common wrong turn here:** marking the root by the low-link test.

## 3. Brute force
Remove each vertex and count components of the rest; it is a cut vertex if the count grows. Time O(V · (V + E)), space O(V + E) [Certain].

**Common wrong turn here:** counting the removed vertex as its own component.

## 4. Target complexity
O(V + E) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Re-running a traversal per vertex repeats work, though one DFS with low-links shows whether a child's subtree can climb above its parent without the parent.

**Common wrong turn here:** not naming low-links.

## 6. Tool and invariant
> low[v] = smallest discovery time reachable from v's subtree with one back edge; a non-root u is a cut vertex iff some child v has low[v] ≥ tin[u]; the root iff it has two or more DFS children.

**Common wrong turn here:** forgetting the root rule.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Iterative DFS with tin and low.
2. On returning from child v to u: update low[u]; mark u if non-root and low[v] ≥ tin[u].
3. Mark roots with ≥ 2 children; return sorted or [−1].

| Input | Expected | What it catches |
|---|---|---|
| `V = 5, edges = [[0, 1], [1, 4], [4, 3], [4, 2], [2, 3]]` | `[1, 4]` | the ordinary case |
| `V = 4, edges = [[0, 1], [1, 2], [2, 3], [3, 0]]` | `[-1]` | a cycle |
| `V = 1, edges = []` | `[-1]` | one vertex |
| `V = 3, edges = [[0, 1], [1, 2]]` | `[1]` | a path |

**Common wrong turn here:** no cycle test.

## If you got stuck
- **At step 3:** a comprehension gap. Remove each vertex of the first test.
- **At step 5:** the real algorithmic difficulty. When can a subtree avoid its parent?
- **At step 7:** an implementation problem. Handle the root separately.
